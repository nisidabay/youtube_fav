#!/usr/bin/env python3
"""URL validation using async worker (aiohttp instead of requests).

All Tk widget calls (treeview.item, messagebox) happen exclusively on the main
thread via the AsyncWorker result queue polled by make_gui.py.
"""

import asyncio
import logging
import queue
from typing import Any, Dict, List

import aiohttp

from async_worker import AsyncWorker  # type: ignore

_logger = logging.getLogger(__name__)

# Browser User-Agent to avoid being blocked/served differently by YouTube
_BROWSER_UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
)

# Max concurrent HTTP requests for URL validation.
# I/O-bound (aiohttp), not CPU-bound — higher values speed up validation
# of large lists. YouTube rate-limits at ~100 req/min, so 10 is safe.
_MAX_CONCURRENT = 10


class UrlValidator:
    """Check URLs and video availability via async HTTP."""

    BROWSER_ERROR_PATTERN = '"status":"ERROR"'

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
                if not (200 <= resp.status < 300):
                    _logger.warning("_try_site %s returned status %d", url, resp.status)
                    return False
                text = await resp.text()
                return UrlValidator.BROWSER_ERROR_PATTERN not in text
        except Exception as exc:
            _logger.warning("_try_site %s failed: %s", url, exc)
            return False

    @staticmethod
    async def _is_valid_url(session: aiohttp.ClientSession, url: str) -> bool:
        """Check if a given URL is valid (HTTPS, returns 2xx).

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
                valid = 200 <= resp.status < 300
                if not valid:
                    _logger.warning(
                        "_is_valid_url %s returned status %d", url, resp.status
                    )
                return valid
        except Exception as exc:
            _logger.warning("_is_valid_url %s failed: %s", url, exc)
            return False

    @staticmethod
    async def _is_youtube_video_available(
        session: aiohttp.ClientSession, url: str
    ) -> bool:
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
        """Validate a single URL with ONE HTTP request and return a result dict.

        Formerly made 2 GETs per YouTube URL (_is_valid_url + _try_site).
        Now fetches once and checks both status and video availability.

        Args:
            session: Shared aiohttp ClientSession.
            item: The treeview item ID for result correlation.
            url: The URL to validate.

        Returns:
            Result dict with type, item, and status.
        """
        try:
            # Fast pre-checks that don't need HTTP
            if url.startswith("http://") or url.startswith("www"):
                return {"type": "validation", "item": item, "status": "unavailable"}

            async with session.get(url) as resp:
                if not (200 <= resp.status < 300):
                    _logger.warning(
                        "Validation %s — %s returned status %d",
                        item,
                        url,
                        resp.status,
                    )
                    return {"type": "validation", "item": item, "status": "unavailable"}

                # YouTube-specific: check playability from the same response
                if "you" in url:
                    text = await resp.text()
                    if UrlValidator.BROWSER_ERROR_PATTERN in text:
                        return {
                            "type": "validation",
                            "item": item,
                            "status": "unavailable",
                        }

                return {"type": "validation", "item": item, "status": "valid"}
        except Exception as exc:
            _logger.warning("Validation %s — %s failed: %s", item, url, exc)
            return {"type": "validation", "item": item, "status": "unavailable"}

    @staticmethod
    async def _validate_all_coro(
        items_with_urls: List[tuple],
        result_queue: queue.Queue,
    ) -> None:
        """Coroutine that validates all URLs with limited concurrency.

        Uses a semaphore to cap concurrent HTTP requests, preventing
        rate limiting (429) and connection resets when validating many URLs.

        Args:
            items_with_urls: List of (item_id, url) tuples.
            result_queue: The worker's result queue for streaming results.
        """
        timeout = aiohttp.ClientTimeout(total=10)
        headers = {"User-Agent": _BROWSER_UA}
        broken_count = 0
        sem = asyncio.Semaphore(_MAX_CONCURRENT)

        async def _validate_with_sem(
            item: str, url: str, session: aiohttp.ClientSession
        ) -> Dict[str, Any]:
            async with sem:
                return await UrlValidator._validate_one(session, item, url)

        async with aiohttp.ClientSession(timeout=timeout, headers=headers) as session:
            coros = [
                _validate_with_sem(item, url, session) for item, url in items_with_urls
            ]
            for coro in asyncio.as_completed(coros):
                try:
                    result = await coro
                except Exception as exc:
                    _logger.warning("_validate_all_coro coroutine crashed: %s", exc)
                    result = {
                        "type": "validation",
                        "item": "unknown",
                        "status": "unavailable",
                    }
                result_queue.put_nowait(result)
                if result.get("status") == "unavailable":
                    broken_count += 1

        result_queue.put_nowait(
            {
                "type": "validation_done",
                "broken_count": broken_count,
            }
        )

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
        items_with_urls = [(item, treeview.item(item, "values")[1]) for item in items]

        worker.submit_task(
            UrlValidator._validate_all_coro(items_with_urls, worker.result_queue),
            task_id="validation",
        )
