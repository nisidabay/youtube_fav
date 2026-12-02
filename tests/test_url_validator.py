"""Tests for UrlValidator with async (aiohttp) interface."""

import asyncio
import queue
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from url_validator import UrlValidator


class TestUrlValidatorAsync:
    """Async tests for URL validation methods."""

    @staticmethod
    def _make_mock_response(status=200, text_body=""):
        """Create a mock aiohttp response that works as an async context manager."""
        mock_resp = MagicMock()
        mock_resp.status = status
        mock_resp.text = AsyncMock(return_value=text_body)
        mock_resp.__aenter__ = AsyncMock(return_value=mock_resp)
        mock_resp.__aexit__ = AsyncMock(return_value=None)
        return mock_resp

    @pytest.mark.asyncio
    async def test_is_valid_url_https_ok(self):
        """Valid HTTPS URL returning 200 should pass."""
        session = MagicMock()
        session.get.return_value = self._make_mock_response(200)

        result = await UrlValidator._is_valid_url(
            session, "https://www.youtube.com/watch"
        )
        assert result is True

    @pytest.mark.asyncio
    async def test_is_valid_url_http_blocked(self):
        """HTTP URLs should be rejected before making a request."""
        session = MagicMock()
        result = await UrlValidator._is_valid_url(session, "http://example.com")
        assert result is False
        session.get.assert_not_called()

    @pytest.mark.asyncio
    async def test_is_valid_url_www_blocked(self):
        """www-prefixed URLs should be rejected."""
        session = MagicMock()
        result = await UrlValidator._is_valid_url(session, "www.example.com")
        assert result is False
        session.get.assert_not_called()

    @pytest.mark.asyncio
    async def test_is_valid_url_non_200(self):
        """Non-200 status should fail."""
        session = MagicMock()
        session.get.return_value = self._make_mock_response(404)

        result = await UrlValidator._is_valid_url(session, "https://example.com/404")
        assert result is False

    @pytest.mark.asyncio
    async def test_is_valid_url_connection_error(self):
        """Connection errors should return False gracefully."""
        session = MagicMock()
        session.get.side_effect = Exception("Connection refused")

        result = await UrlValidator._is_valid_url(session, "https://example.com")
        assert result is False

    @pytest.mark.asyncio
    async def test_try_site_video_available(self):
        """YouTube video that exists should pass _try_site."""
        session = MagicMock()
        session.get.return_value = self._make_mock_response(
            200, '{"playabilityStatus":{"status":"OK"}}'
        )

        result = await UrlValidator._try_site(
            session, "https://youtube.com/watch?v=abc"
        )
        assert result is True

    @pytest.mark.asyncio
    async def test_try_site_browser_error(self):
        """Video with BROWSER_ERROR in response should fail."""
        session = MagicMock()
        session.get.return_value = self._make_mock_response(
            200, f'{{"playabilityStatus":{UrlValidator.BROWSER_ERROR_PATTERN}}}'
        )

        result = await UrlValidator._try_site(
            session, "https://youtube.com/watch?v=xyz"
        )
        assert result is False

    @pytest.mark.asyncio
    async def test_validate_one_valid_youtube(self):
        """A valid YouTube URL should return status='valid' (single GET)."""
        session = MagicMock()
        session.get.return_value = self._make_mock_response(
            200, '{"playabilityStatus":{"status":"OK"}}'
        )

        result = await UrlValidator._validate_one(
            session, "I001", "https://www.youtube.com/watch?v=abc"
        )
        assert result == {"type": "validation", "item": "I001", "status": "valid"}
        # Single GET: no double-fetch
        assert session.get.call_count == 1

    @pytest.mark.asyncio
    async def test_validate_one_youtube_unavailable(self):
        """YouTube URL with BROWSER_ERROR in response should return 'unavailable'."""
        session = MagicMock()
        session.get.return_value = self._make_mock_response(
            200,
            f'body {{"playabilityStatus":{UrlValidator.BROWSER_ERROR_PATTERN}}} tail',
        )

        result = await UrlValidator._validate_one(
            session, "I001", "https://www.youtube.com/watch?v=gone"
        )
        assert result == {"type": "validation", "item": "I001", "status": "unavailable"}

    @pytest.mark.asyncio
    async def test_validate_one_non_youtube_valid(self):
        """A non-YouTube 2xx URL should return 'valid' (no playability check)."""
        session = MagicMock()
        session.get.return_value = self._make_mock_response(200)

        result = await UrlValidator._validate_one(
            session, "I003", "https://example.com/page"
        )
        assert result == {"type": "validation", "item": "I003", "status": "valid"}

    @pytest.mark.asyncio
    async def test_validate_one_invalid_url(self):
        """A non-2xx URL should return 'unavailable'."""
        session = MagicMock()
        session.get.return_value = self._make_mock_response(404)

        result = await UrlValidator._validate_one(
            session, "I002", "https://example.com/broken"
        )
        assert result == {"type": "validation", "item": "I002", "status": "unavailable"}

    @pytest.mark.asyncio
    async def test_validate_all_coro_streams_results(self):
        """_validate_all_coro should stream individual results + done marker.

        Also verifies: only one get() call per URL (no double-fetch).
        """
        result_q = queue.Queue()

        items_with_urls = [
            ("I001", "https://www.youtube.com/watch?v=good"),
            ("I002", "https://example.com/broken"),
        ]

        call_counts = {}

        async def mock_validate_one(session, item, url):
            call_counts[url] = call_counts.get(url, 0) + 1
            if "good" in url:
                return {"type": "validation", "item": item, "status": "valid"}
            return {"type": "validation", "item": item, "status": "unavailable"}

        with patch.object(UrlValidator, "_validate_one", side_effect=mock_validate_one):
            await UrlValidator._validate_all_coro(items_with_urls, result_q)

        # Drain results
        results = []
        while not result_q.empty():
            results.append(result_q.get_nowait())

        assert len(results) == 3  # 2 individual + 1 done
        done = [r for r in results if r["type"] == "validation_done"]
        assert len(done) == 1
        assert done[0]["broken_count"] == 1

        # Each URL validated exactly once (no double-fetch)
        assert call_counts["https://www.youtube.com/watch?v=good"] == 1
        assert call_counts["https://example.com/broken"] == 1
