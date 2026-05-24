#!/usr/bin/env python3
"""Async worker running an asyncio event loop on a daemon thread.

Provides:
  - FIFO task queue + result queue (both asyncio.Queue)
  - submit_task(coro, task_id) → enqueue for execution
  - get_results() → drain result queue, return list[dict]
  - has_pending_tasks() → bool
  - start() / shutdown() lifecycle
"""

import asyncio
import queue
import threading
import time
from typing import Any, Coroutine, Dict, List


class AsyncWorker:
    """Single asyncio event loop on a daemon thread with task/result queues.

    Task queue uses asyncio.Queue (internal to event loop).
    Result queue uses queue.Queue (thread-safe for cross-thread access).
    """

    def __init__(self) -> None:
        self._task_queue: asyncio.Queue[tuple] = asyncio.Queue()
        self.result_queue: queue.Queue[Dict[str, Any]] = queue.Queue()
        self._thread: threading.Thread | None = None
        self._loop: asyncio.AbstractEventLoop | None = None
        self._loop_ready: threading.Event = threading.Event()
        self._shutdown_flag: bool = False
        self._pending_count: int = 0
        self._lock: threading.Lock = threading.Lock()

    def start(self) -> None:
        """Start the daemon thread running the asyncio event loop."""
        if self._thread is not None and self._thread.is_alive():
            return
        self._shutdown_flag = False
        self._loop_ready.clear()
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()
        # Wait for event loop to be ready (up to 2 seconds)
        self._loop_ready.wait(timeout=2.0)

    def _run_loop(self) -> None:
        """Thread target — runs the asyncio event loop until shutdown."""
        self._loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self._loop)
        self._loop_ready.set()
        try:
            self._loop.run_until_complete(self._worker())
        except asyncio.CancelledError:
            pass

    async def _worker(self) -> None:
        """Coroutine that drains the task queue and runs tasks sequentially."""
        while not self._shutdown_flag:
            try:
                # Wait for next task with a short timeout so we can check shutdown
                task_item = await asyncio.wait_for(
                    self._task_queue.get(), timeout=0.1
                )
            except (asyncio.TimeoutError, asyncio.CancelledError):
                continue

            coro, task_id = task_item
            try:
                result = await coro
                if result is not None:
                    result["task_id"] = task_id
                    self.result_queue.put_nowait(result)
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                self.result_queue.put_nowait({
                    "type": "error",
                    "task_id": task_id,
                    "message": str(exc),
                })
            finally:
                with self._lock:
                    self._pending_count -= 1
                self._task_queue.task_done()

    def submit_task(self, coro: Coroutine, task_id: str = "") -> None:
        """Submit a coroutine to the worker for execution.

        Args:
            coro: The async coroutine to execute.
            task_id: Optional identifier for result correlation.
        """
        with self._lock:
            self._pending_count += 1
        if self._loop is not None and self._loop.is_running():
            asyncio.run_coroutine_threadsafe(
                self._task_queue.put((coro, task_id)), self._loop
            )
        else:
            raise RuntimeError("AsyncWorker event loop is not running")

    def get_results(self) -> List[Dict[str, Any]]:
        """Drain all available results from the result queue (non-blocking).

        Returns:
            List of result dicts. Empty list if no results available.
        """
        results: List[Dict[str, Any]] = []
        while not self.result_queue.empty():
            try:
                results.append(self.result_queue.get_nowait())
            except queue.Empty:
                break
        return results

    def has_pending_tasks(self) -> bool:
        """Check if there are tasks still running or queued.

        Returns:
            True if any tasks are pending.
        """
        with self._lock:
            return self._pending_count > 0

    def shutdown(self) -> None:
        """Cleanly shut down the worker: cancel running tasks, stop loop, join thread.

        Waits up to 5 seconds for pending tasks to complete.
        """
        self._shutdown_flag = True
        if self._loop is not None and self._loop.is_running():
            # Cancel all pending tasks
            for task in asyncio.all_tasks(self._loop):
                task.cancel()
            # Schedule loop stop
            self._loop.call_soon_threadsafe(self._loop.stop)

            # Give tasks up to 5s to finish
            deadline: float = 5.0
            start = time.monotonic()
            while time.monotonic() - start < deadline:
                with self._lock:
                    if self._pending_count == 0:
                        break
                time.sleep(0.05)

        if self._thread is not None and self._thread.is_alive():
            self._thread.join(timeout=6.0)
