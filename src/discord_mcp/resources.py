"""Resource handler implementations for Discord read operations.

These are pure async functions that can be tested independently of MCP.
All functions take the Discord client as the first argument.
Returns dicts/lists for easy serialization.
"""

from typing import Any

import discord
from discord.ext import commands

from .client import fetch_guild_channels_raw, parse_id, require_messageable_channel
from .permissions import PERMISSION_PRESETS, describe_permissions


async def list_servers(client: commands.Bot) -> list[dict[str, Any]]:
    """List all servers the bot has access to."""
    servers = []
    for guild in client.guilds:
        servers.append(
            {
                "id": str(guild.id),
                "name": guild.name,
                "member_count": guild.member_count,
                "created_at": guild.created_at.isoformat(),
            }
        )
    return servers


async def get_server_info(client: commands.Bot, server_id: str) -> dict[str, Any]:
    """Get information about a Discord server."""
    guild = await client.fetch_guild(parse_id(server_id, "server_id"), with_counts=True)
    return {
        "name": guild.name,
        "id": str(guild.id),
        "owner_id": str(guild.owner_id),
        "member_count": guild.approximate_member_count,
        "created_at": guild.created_at.isoformat(),
        "description": guild.description,
        "premium_tier": guild.premium_tier,
        "explicit_content_filter": str(guild.explicit_content_filter),
    }


async def get_channels(client: commands.Bot, server_id: str) -> list[dict[str, Any]]:
    """Get a list of all channels in a Discord server."""
    guild_id = parse_id(server_id, "server_id")
    return await fetch_guild_channels_raw(client, guild_id)


async def list_members(client: commands.Bot, server_id: str, limit: int = 100) -> list[dict[str, Any]]:
    """Get a list of members in a server."""
    if limit < 1:
        raise ValueError("limit must be at least 1")
    guild = await client.fetch_guild(parse_id(server_id, "server_id"))
    actual_limit = min(limit, 1000)
    members = []
    async for member in guild.fetch_members(limit=actual_limit):
        members.append(
            {
                "id": str(member.id),
                "name": member.name,
                "nick": member.nick,
                "joined_at": member.joined_at.isoformat() if member.joined_at else None,
                "roles": [str(role.id) for role in member.roles[1:]],
            }
        )
    return members


async def list_roles(client: commands.Bot, server_id: str) -> list[dict[str, Any]]:
    """Get a list of all roles in a Discord server."""
    guild = await client.fetch_guild(parse_id(server_id, "server_id"))
    roles = await guild.fetch_roles()
    return [
        {
            "id": str(role.id),
            "name": role.name,
            "color": str(role.color),
            "position": role.position,
            "mentionable": role.mentionable,
        }
        for role in sorted(roles, key=lambda r: r.position, reverse=True)
    ]


async def read_messages(
    client: commands.Bot,
    channel_id: str,
    limit: int = 50,
    before: str | None = None,
    after: str | None = None,
    oldest_first: bool = False,
) -> list[dict[str, Any]]:
    """Read messages from a channel or thread.

    Args:
        client: The Discord bot client.
        channel_id: ID of a text channel or thread.
        limit: Max messages to return (capped at 100).
        before: Message ID — fetch messages older than this.
        after: Message ID — fetch messages newer than this.
        oldest_first: Return messages in chronological order.
    """
    if before is not None and after is not None:
        raise ValueError("before and after are mutually exclusive")
    if limit < 1:
        raise ValueError("limit must be at least 1")
    channel = await client.fetch_channel(parse_id(channel_id, "channel_id"))
    messageable = require_messageable_channel(channel, channel_id)
    actual_limit = min(limit, 100)

    history_kwargs: dict[str, Any] = {"limit": actual_limit, "oldest_first": oldest_first}
    if before is not None:
        history_kwargs["before"] = discord.Object(id=parse_id(before, "before"))
    if after is not None:
        history_kwargs["after"] = discord.Object(id=parse_id(after, "after"))

    messages = []
    async for message in messageable.history(**history_kwargs):
        reaction_data = []
        for reaction in message.reactions:
            emoji = reaction.emoji
            if isinstance(emoji, str):
                emoji_str = emoji
            elif hasattr(emoji, "name") and emoji.name:
                emoji_str = emoji.name
            else:
                emoji_str = str(emoji.id)
            reaction_data.append({"emoji": emoji_str, "count": reaction.count})

        attachment_data = [
            {
                "filename": att.filename,
                "url": att.url,
                "content_type": att.content_type,
            }
            for att in message.attachments
        ]

        embed_data = [
            {
                "title": emb.title,
                "description": emb.description,
                "url": emb.url,
            }
            for emb in message.embeds
        ]

        messages.append(
            {
                "id": str(message.id),
                "author": str(message.author),
                "content": message.content,
                "timestamp": message.created_at.isoformat(),
                "reactions": reaction_data,
                "attachments": attachment_data,
                "embeds": embed_data,
            }
        )
    return messages


async def get_user_info(client: commands.Bot, user_id: str) -> dict[str, Any]:
    """Get information about a Discord user."""
    user = await client.fetch_user(parse_id(user_id, "user_id"))
    return {
        "id": str(user.id),
        "name": user.name,
        "discriminator": user.discriminator,
        "bot": user.bot,
        "created_at": user.created_at.isoformat(),
    }


async def list_bot_guilds(client: commands.Bot) -> list[dict[str, Any]]:
    """List guilds the bot is in with read-access status per guild.

    Uses ``guild.me.guild_permissions`` to check whether the bot has
    the View Channels and Read Message History permissions (the
    ``read_only`` preset).
    """
    read_only_value = PERMISSION_PRESETS["read_only"]
    results: list[dict[str, Any]] = []
    for guild in client.guilds:
        me = guild.me
        perms = me.guild_permissions if me is not None else discord.Permissions.none()
        has_read = (perms.value & read_only_value) == read_only_value
        results.append(
            {
                "id": str(guild.id),
                "name": guild.name,
                "has_read_access": has_read,
                "permissions_value": perms.value,
            }
        )
    return results


async def audit_bot_permissions(client: commands.Bot, server_id: str) -> dict[str, Any]:
    """Audit bot permissions in a guild against each preset profile.

    Reports the bot's effective permissions and which preset profiles
    are fully satisfied. For unsatisfied presets, lists missing permissions.
    """
    guild = await client.fetch_guild(parse_id(server_id, "server_id"))
    me = guild.me
    if me is None:
        # REST-fetched guilds do not populate guild.me; fetch the bot member.
        if client.user is None:
            raise ValueError("Bot user not available")
        me = await guild.fetch_member(client.user.id)
    perms = me.guild_permissions
    is_admin = perms.administrator

    preset_results: dict[str, Any] = {}
    for preset_name, preset_value in PERMISSION_PRESETS.items():
        if is_admin:
            satisfied = True
            missing: list[str] = []
        else:
            missing_bits = preset_value & ~perms.value
            satisfied = missing_bits == 0
            missing = describe_permissions(missing_bits)
        preset_results[preset_name] = {
            "satisfied": satisfied,
            "missing": missing,
        }

    return {
        "guild_id": str(guild.id),
        "guild_name": guild.name,
        "permissions_value": perms.value,
        "permissions": describe_permissions(perms.value),
        "is_admin": is_admin,
        "presets": preset_results,
    }
