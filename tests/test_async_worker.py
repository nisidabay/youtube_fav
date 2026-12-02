"""Unit tests for AsyncWorker lifecycle, task submission, and result handling."""

import asyncio
import time

import pytest

from async_worker import AsyncWorker


class TestAsyncWorkerLifecycle:
    """Test worker start, stop, and thread management."""

    def test_start_creates_daemon_thread(self):
        """Worker.start() should spawn a daemon thread with running event loop."""
        worker = AsyncWorker()
        worker.start()

        assert worker._thread is not None
        assert worker._thread.is_alive()
        assert worker._thread.daemon is True

        worker.shutdown()

    def test_start_idempotent(self):
        """Calling start() twice should not create a second thread."""
        worker = AsyncWorker()
        worker.start()
        thread1 = worker._thread
        worker.start()
        thread2 = worker._thread

        assert thread1 is thread2

        worker.shutdown()

    def test_shutdown_stops_loop(self):
        """shutdown() should stop the event loop and join the thread."""
        worker = AsyncWorker()
        worker.start()
        worker.shutdown()

        # Thread should no longer be alive after join
        worker._thread.join(timeout=2.0)
        assert not worker._thread.is_alive()

    def test_shutdown_with_pending_tasks(self):
        """shutdown() should not hang even with pending tasks.

        Note: the worker does NOT cancel in-flight tasks — it sets a flag
        and waits for the thread to finish. Pending tasks that never complete
        will keep has_pending_tasks() returning True after shutdown.
        """
        worker = AsyncWorker()
        worker.start()

        # Submit a task that never completes
        async def never_ending():
            await asyncio.sleep(999)

        worker.submit_task(never_ending(), task_id="forever")
        time.sleep(0.05)  # Let the task start

        # Should not hang
        worker.shutdown()


class TestAsyncWorkerTaskSubmission:
    """Test submit_task, get_results, and has_pending_tasks."""

    def test_submit_and_get_results(self):
        """Basic task → result round-trip."""
        worker = AsyncWorker()
        worker.start()

        async def add(a, b):
            return {"type": "sum", "result": a + b}

        worker.submit_task(add(3, 4), task_id="math")
        # Wait for task to complete
        time.sleep(0.3)

        results = worker.get_results()
        assert len(results) == 1
        assert results[0]["type"] == "sum"
        assert results[0]["result"] == 7
        assert results[0]["task_id"] == "math"
        assert not worker.has_pending_tasks()

        worker.shutdown()

    def test_fifo_ordering(self):
        """Tasks should execute in FIFO order."""
        worker = AsyncWorker()
        worker.start()

        results = []

        async def produce(value):
            return {"type": "order", "value": value}

        worker.submit_task(produce("first"), task_id="1")
        worker.submit_task(produce("second"), task_id="2")

        time.sleep(0.3)
        results = worker.get_results()

        assert results[0]["value"] == "first"
        assert results[1]["value"] == "second"

        worker.shutdown()

    def test_has_pending_tasks(self):
        """has_pending_tasks should reflect active task count."""
        worker = AsyncWorker()
        worker.start()

        async def slow_task():
            await asyncio.sleep(0.5)
            return {"type": "done"}

        assert not worker.has_pending_tasks()

        worker.submit_task(slow_task(), task_id="slow")
        time.sleep(0.05)  # Let it start
        assert worker.has_pending_tasks()

        time.sleep(0.6)
        assert not worker.has_pending_tasks()

        worker.shutdown()

    def test_error_isolation(self):
        """One failed task should not break subsequent tasks."""
        worker = AsyncWorker()
        worker.start()

        async def crash():
            raise ValueError("intentional crash")

        async def succeed():
            return {"type": "ok"}

        worker.submit_task(crash(), task_id="bad")
        worker.submit_task(succeed(), task_id="good")

        time.sleep(0.3)
        results = worker.get_results()

        assert len(results) == 2
        # First result should be error
        assert results[0]["type"] == "error"
        assert results[0]["message"] == "intentional crash"
        # Second result should be success
        assert results[1]["type"] == "ok"

        assert not worker.has_pending_tasks()
        worker.shutdown()

    def test_get_results_empty_when_idle(self):
        """get_results should return empty list when nothing available."""
        worker = AsyncWorker()
        worker.start()
        results = worker.get_results()
        assert results == []

        worker.shutdown()

    def test_submit_task_raises_when_not_running(self):
        """submit_task should raise if worker is not started."""
        worker = AsyncWorker()

        # Create a coroutine object (don't run it)
        async def dummy():
            return {"type": "never"}

        coro = dummy()

        with pytest.raises(RuntimeError, match="not running"):
            worker.submit_task(coro, task_id="nope")

        # Clean up the unrun coroutine to avoid ResourceWarning
        coro.close()
