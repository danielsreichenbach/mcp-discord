"""Unit tests for server argument parsing and main entry point.

Tests for _parse_args and the transport selection in main().
"""

from unittest import mock

import pytest

from discord_mcp import server


class TestParseArgs:
    """Tests for _parse_args."""

    def test_defaults(self):
        args = server._parse_args([])
        assert args.transport == "stdio"
        assert args.host == "127.0.0.1"
        assert args.port == 8000
        assert args.path == "/mcp"

    def test_stdio_explicit(self):
        args = server._parse_args(["--transport", "stdio"])
        assert args.transport == "stdio"

    def test_streamable_http(self):
        args = server._parse_args(
            ["--transport", "streamable-http", "--host", "0.0.0.0", "--port", "8765", "--path", "/custom"]
        )
        assert args.transport == "streamable-http"
        assert args.host == "0.0.0.0"
        assert args.port == 8765
        assert args.path == "/custom"

    def test_port_is_int(self):
        args = server._parse_args(["--port", "9000"])
        assert isinstance(args.port, int)
        assert args.port == 9000

    def test_invalid_transport_exits(self):
        with pytest.raises(SystemExit):
            server._parse_args(["--transport", "bogus"])


class TestMain:
    """Tests for main() transport selection."""

    def test_stdio_default(self):
        ns = server._parse_args([])
        with (
            mock.patch.object(server.mcp, "run") as mock_run,
            mock.patch.object(server, "_parse_args", return_value=ns),
        ):
            server.main()
        mock_run.assert_called_once_with()

    def test_streamable_http(self):
        ns = server._parse_args(
            ["--transport", "streamable-http", "--host", "0.0.0.0", "--port", "8765", "--path", "/custom"]
        )
        with (
            mock.patch.object(server.mcp, "run") as mock_run,
            mock.patch.object(server, "_parse_args", return_value=ns),
        ):
            server.main()
        mock_run.assert_called_once_with(
            transport="streamable-http",
            host="0.0.0.0",
            port=8765,
            streamable_http_path="/custom",
        )
