#!/usr/bin/env python3
"""URL validation using async worker (aiohttp instead of requests).

All Tk widget calls (treeview.item, messagebox) happen exclusively on the main
thread via the AsyncWorker result queue polled by make_gui.py.
"""

import asyncio
import queue
from typing import Any, Dict, List

import aiohttp

from async_worker import AsyncWorker  # type: ignore


class UrlValidator:
    """Check URLs and video availability via async HTTP."""

    BROWSER_ERROR = (
        '"playabilityStatus":{"status":"ERROR","reason":"El vídeo no está disponible"'
    )

    @staticmethod
    async def _try_site(session: aiohttp.ClientSession, url: str) -> bool:
        """Check if a given URL is accessible (YouTube-specific check).

        Args:
            session: An active aiohttp ClientSession.
            url: The URL to check.

        Returns:
            True if the URL is accessible and the video is available.
        """
        try:
            async with session.get(url) as resp:
                if resp.status != 200:
                    return False
                text = await resp.text()
                return UrlValidator.BROWSER_ERROR not in text
        except Exception:
            return False

    @staticmethod
    async def _is_valid_url(session: aiohttp.ClientSession, url: str) -> bool:
        """Check if a given URL is valid (HTTPS, returns 200).

        Args:
            session: An active aiohttp ClientSession.
            url: The URL to check.

        Returns:
            True if the URL is valid.
        """
        if url.startswith("http://") or url.startswith("www"):
            return False

        try:
            async with session.get(url) as resp:
                return resp.status == 200
        except Exception:
            return False

    @staticmethod
    async def _is_youtube_video_available(session: aiohttp.ClientSession, url: str) -> bool:
        """Check if a YouTube video is available at the given URL.

        Args:
            session: An active aiohttp ClientSession.
            url: The URL to check.

        Returns:
            True if the YouTube video is available.
        """
        return await UrlValidator._try_site(session, url)

    @staticmethod
    async def _validate_one(
        session: aiohttp.ClientSession,
        item: str,
        url: str,
    ) -> Dict[str, Any]:
        """Validate a single URL and return a result dict.

        Args:
            session: Shared aiohttp ClientSession.
            item: The treeview item ID for result correlation.
            url: The URL to validate.

        Returns:
            Result dict with type, item, and status.
        """
        try:
            if not await UrlValidator._is_valid_url(session, url):
                return {"type": "validation", "item": item, "status": "unavailable"}

            if "you" in url:
                if not await UrlValidator._is_youtube_video_available(session, url):
                    return {"type": "validation", "item": item, "status": "unavailable"}

            return {"type": "validation", "item": item, "status": "valid"}
        except Exception:
            return {"type": "validation", "item": item, "status": "unavailable"}

    @staticmethod
    async def _validate_all_coro(
        items_with_urls: List[tuple],
        result_queue: queue.Queue,
    ) -> None:
        """Coroutine that validates all URLs concurrently and streams results.

        Args:
            items_with_urls: List of (item_id, url) tuples.
            result_queue: The worker's result queue for streaming results.
        """
        timeout = aiohttp.ClientTimeout(total=10)
        broken_count = 0
        async with aiohttp.ClientSession(timeout=timeout) as session:
            coros = [
                UrlValidator._validate_one(session, item, url)
                for item, url in items_with_urls
            ]
            for coro in asyncio.as_completed(coros):
                try:
                    result = await coro
                except Exception:
                    result = {"type": "validation", "item": "unknown", "status": "unavailable"}
                result_queue.put_nowait(result)
                if result.get("status") == "unavailable":
                    broken_count += 1

        result_queue.put_nowait({
            "type": "validation_done",
            "broken_count": broken_count,
        })

    @staticmethod
    def check_video_availability(
        treeview,
        worker: AsyncWorker,
    ) -> None:
        """Submit URL validation to the async worker.

        Takes a snapshot of treeview items at call time. All Tk widget
        updates happen later via result polling in make_gui.py.

        Args:
            treeview: The ttk.Treeview containing video links.
            worker: The AsyncWorker instance.
        """
        # Snapshot treeview items at submission time
        items = list(treeview.get_children())
        items_with_urls = [
            (item, treeview.item(item, "values")[2])
            for item in items
        ]

        worker.submit_task(
            UrlValidator._validate_all_coro(items_with_urls, worker.result_queue),
            task_id="validation",
        )
