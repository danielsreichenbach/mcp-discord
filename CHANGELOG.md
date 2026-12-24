# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/).

## [Unreleased]

## [0.3.0] - 2026-12-24

### Added

- Streamable HTTP transport (`--transport streamable-http --host --port --path`), serving one Discord bot to multiple MCP clients over a single gateway connection. stdio remains the default.
- PID-tagged Discord connection lifecycle logging (`on_ready`, `on_resumed`, `on_disconnect`, bot start, 30s ready timeout) to diagnose gateway flapping from concurrent stdio sessions sharing one bot token.
- OpenCode remote (streamable-http) client configuration example in the README.
- Input validation for every tool argument against documented Discord API limits: snowflake IDs (positive integers), audit log reasons (1-512 characters), channel topics (1024 characters), role names (1-100), role colors (0-0xFFFFFF), non-negative permission bitfields, message content (2000 characters), channel names (1-100), nicknames (32 characters), emoji images (256 KiB), invite `max_age` (0-604800) and `max_uses` (0-100), timeouts (28 days), reaction emoji format, and list limits (at least 1). Invalid values fail with a descriptive error before any API call.

### Changed

- Setup now uses mise to provide `uv` and Python 3.14 (pinned in `.python-version`); run `mise install` then `uv sync`.
- README and AGENTS.md updated to document both stdio and streamable-http transports.
- Permission bits and presets moved to `permissions.py` and derived from `discord.Permissions` instead of hardcoded values.
- `list_roles` no longer returns `member_count`; `fetch_guild` does not populate the member cache, so the field was always null.
- `ban_member` uses the current `delete_message_seconds` API field instead of the deprecated `delete_message_days` (the tool parameter remains in days).
- `list_pinned_messages` uses the current pin endpoint (async iterator) and includes `pinned_at`.
- Voice channel bitrate ceiling raised to 384000; the accepted maximum depends on the server boost level. The `bitrate` documentation no longer claims 128000 is the VIP cap.
- Dependencies updated: `mcp` 2.4.1, `discord.py` 2.7.1, `ruff` 0.17.8.

### Fixed

- Permission presets used wrong bits: "Manage Roles" mapped to Manage Nicknames, "Manage Webhooks" mapped to Manage Roles, and "Moderate Members" mapped to Create Events. Generated "full" invites could not manage roles or time out members.
- The "moderate" preset now includes Moderate Members.
- Audit log action names corrected: message events are 72-75 (deletions were reported as pins; pins and unpins as unknown), app command permission updates are 121, and 140 is auto moderation rule creation. Missing event types added (16, 33, 130-132, 141-146, 150-151, 163-167, 190-193).
- Audit log entries with only `before` (deletions) or only `after` (creations) now report their changes.
- `get_audit_log` passes a Snowflake to the user filter instead of fetching the user first; an unknown user returns no entries instead of "Server not found".
- `kick_member` and `edit_member` classify missing resources by Discord error code (10004 = unknown guild) instead of message text.
- `moderate_message` rejects negative timeout minutes and maps NotFound, Forbidden, and HTTP errors like the other handlers.
- `ban_member` and `unban_member` report the correct missing resource instead of blaming the server.
- Message tools report a missing channel as "Channel or message not found" instead of naming a message.
- `reorder_channels` rejects a `parent_id` that is not a category instead of ignoring it.
- `create_emoji` rejects unknown role IDs instead of dropping them, and reports malformed data URIs and invalid base64 with descriptive errors.
- `_tool` converts any unmapped `discord.HTTPException` to `ToolError`.
- `list_threads` includes announcement, forum, and media channels and private archived threads.
- `bulk_delete_messages` passes message IDs to Discord instead of fetching each message first.
- Dockerfile builds again: replaced the undefined `app` owner with a numeric UID, dropped the unused `/root/.local` copy, and added `.dockerignore`.

## [0.2.1] - 2026-09-02

### Fixed

- Tool domain errors (invalid IDs, out-of-range values) now surface their message to the caller instead of the generic "Error executing tool" text. MCP SDK v2 treats a raised `ValueError` as a crash and strips its message; tool registration now converts `ValueError` to `ToolError` so the text reaches the model.

## [0.2.0] - 2026-09-02

### Added
- 27 server management tools: member moderation (`kick_member`, `ban_member`, `unban_member`, `list_bans`, `edit_member`, `remove_timeout`), role management (`create_role`, `edit_role`, `delete_role`, `reorder_roles`), channel management (`create_voice_channel`, `create_category`, `reorder_channels`), invites (`create_invite`, `list_server_invites`, `list_channel_invites`, `delete_invite`), audit log (`get_audit_log`), emojis (`list_emojis`, `create_emoji`, `delete_emoji`), and pin/delete reactions.
- Bot invite and permission tools: `generate_invite_url`, `list_bot_guilds`, `audit_bot_permissions`
- `list_roles` tool and `list_threads` tool
- `read_messages` pagination (`limit`, `before`, `after`, `oldest_first`) plus attachment and embed metadata
- `client.py`, `handlers.py`, `resources.py` modules (4-module split with pure async handlers that take a `commands.Bot`)
- Unit, MCP protocol-level, and live integration test suites (mocked `discord.py` objects)
- Ruff linter/formatter and pyright type checker as dev dependencies, configured in `pyproject.toml`
- Type annotations across the source
- Conventional Commits and communication guidelines in `AGENTS.md`
- `DISCORD_TOKEN` read from the environment; startup requires it

### Changed

- Migrated from MCP SDK v1 (`FastMCP`) to MCP SDK v2 (`MCPServer` with a lifespan that manages the Discord bot connection)
- Split the server into `client.py`, `handlers.py`, `resources.py`, `server.py` modules
- Moved to `discord.py>=2.3.0` with `message_content` and `members` intents enabled
- `read_messages` output now includes message IDs, authors, content, and attachment/embed fields
- `get_server_info` uses `fetch_guild(with_counts=True)` for accurate member counts
- Tool functions return structured data (`dict`/`list`) instead of text
- `get_channels` now raises on errors instead of returning an error string
- Bot shutdown has timeouts to prevent hanging on Ctrl-C
- Moved the server import into `main()` in `__init__.py` and dropped the `asyncio.run` wrapper

### Fixed

- `get_server_info` returned `member_count: None` for servers with fewer than 500 members
- `read_messages` did not expose message IDs, making reaction and moderation tools unusable
- `message.delete()` was called with an unsupported `reason` keyword argument
- `remove_reaction` and `on_ready` accessed `.user`/`.name` without a None guard
- f-string without placeholders in the `get_user_info` response

### Removed

- Real-time monitoring implementation plan (`TODO-MONITORING.md`)
- Hardcoded `DISCORD_TOKEN` from the Dockerfile
- Smithery deployment configuration
- `tracemalloc` import and startup call

## [0.1.0] - 2026-02-17

Forked from [hanweg/mcp-discord](https://github.com/hanweg/mcp-discord). This version captures the state of the upstream project plus fork setup.

### Added

- MCP server exposing Discord bot operations over stdio transport
- Tools: `send_message`, `read_messages`, `get_user_info`, `moderate_message`
- Tools: `get_server_info`, `get_channels`, `list_members`, `list_servers`
- Tools: `add_role`, `remove_role`
- Tools: `create_text_channel`, `delete_channel`
- Tools: `add_reaction`, `add_multiple_reactions`, `remove_reaction`
- Windows stdout encoding fix for Unicode support
- `@require_discord_client` decorator to guard tool calls until bot is connected
- Dockerfile and Smithery configuration for deployment
- `AGENTS.md` with architecture documentation

### Changed

- Switched package management from pip/requirements.txt to uv
- Updated repository URLs to point to the fork
