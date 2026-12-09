"""Discord permission bits and preset permission profiles.

Bit values come from ``discord.Permissions`` instead of hardcoded hex values,
so they cannot drift from the library or from Discord's definitions.
"""

from __future__ import annotations

import discord

# (permission attribute on discord.Permissions, display name)
# Ordered by bit value. Aliases use one canonical attribute.
_PERMISSION_ATTRIBUTES: list[tuple[str, str]] = [
    ("create_instant_invite", "Create Instant Invite"),
    ("kick_members", "Kick Members"),
    ("ban_members", "Ban Members"),
    ("administrator", "Administrator"),
    ("manage_channels", "Manage Channels"),
    ("manage_guild", "Manage Server"),
    ("add_reactions", "Add Reactions"),
    ("view_audit_log", "View Audit Log"),
    ("priority_speaker", "Priority Speaker"),
    ("stream", "Video"),
    ("view_channel", "View Channels"),
    ("send_messages", "Send Messages"),
    ("send_tts_messages", "Send TTS Messages"),
    ("manage_messages", "Manage Messages"),
    ("embed_links", "Embed Links"),
    ("attach_files", "Attach Files"),
    ("read_message_history", "Read Message History"),
    ("mention_everyone", "Mention Everyone"),
    ("external_emojis", "Use External Emojis"),
    ("view_guild_insights", "View Server Insights"),
    ("connect", "Connect"),
    ("speak", "Speak"),
    ("mute_members", "Mute Members"),
    ("deafen_members", "Deafen Members"),
    ("move_members", "Move Members"),
    ("use_voice_activation", "Use Voice Activity"),
    ("change_nickname", "Change Nickname"),
    ("manage_nicknames", "Manage Nicknames"),
    ("manage_roles", "Manage Roles"),
    ("manage_webhooks", "Manage Webhooks"),
    ("manage_expressions", "Manage Expressions"),
    ("use_application_commands", "Use Application Commands"),
    ("request_to_speak", "Request to Speak"),
    ("manage_events", "Manage Events"),
    ("manage_threads", "Manage Threads"),
    ("create_public_threads", "Create Public Threads"),
    ("create_private_threads", "Create Private Threads"),
    ("external_stickers", "Use External Stickers"),
    ("send_messages_in_threads", "Send Messages in Threads"),
    ("use_embedded_activities", "Use Embedded Activities"),
    ("moderate_members", "Moderate Members"),
    ("view_creator_monetization_analytics", "View Creator Monetization Analytics"),
    ("use_soundboard", "Use Soundboard"),
    ("create_expressions", "Create Expressions"),
    ("create_events", "Create Events"),
    ("use_external_sounds", "Use External Sounds"),
    ("send_voice_messages", "Send Voice Messages"),
    ("set_voice_channel_status", "Set Voice Channel Status"),
    ("send_polls", "Create Polls"),
    ("use_external_apps", "Use External Apps"),
    ("pin_messages", "Pin Messages"),
    ("bypass_slowmode", "Bypass Slowmode"),
]

# Read bits from discord.Permissions so they cannot drift. Attributes missing
# from older discord.py releases are skipped instead of breaking import.
_BIT_BY_ATTRIBUTE: dict[str, int] = {
    attribute: discord.Permissions.VALID_FLAGS[attribute]
    for attribute, _ in _PERMISSION_ATTRIBUTES
    if attribute in discord.Permissions.VALID_FLAGS
}

PERMISSION_FLAGS: list[tuple[int, str]] = [
    (_BIT_BY_ATTRIBUTE[attribute], name) for attribute, name in _PERMISSION_ATTRIBUTES if attribute in _BIT_BY_ATTRIBUTE
]


def _bits(*attributes: str) -> int:
    """Combine permission attributes into a single bitwise value."""
    value = 0
    for attribute in attributes:
        value |= _BIT_BY_ATTRIBUTE.get(attribute, 0)
    return value


_PRESET_ATTRIBUTES: dict[str, tuple[str, ...]] = {
    "read_only": (
        "view_channel",
        "read_message_history",
    ),
    "moderate": (
        "view_channel",
        "read_message_history",
        "manage_messages",
        "kick_members",
        "ban_members",
        "moderate_members",
    ),
    "full": (
        "view_channel",
        "read_message_history",
        "send_messages",
        "send_messages_in_threads",
        "manage_messages",
        "add_reactions",
        "embed_links",
        "attach_files",
        "pin_messages",
        "manage_threads",
        "view_audit_log",
        "manage_guild",
        "manage_roles",
        "manage_channels",
        "create_instant_invite",
        "manage_nicknames",
        "manage_expressions",
        "kick_members",
        "ban_members",
        "moderate_members",
        "mute_members",
        "deafen_members",
        "move_members",
    ),
}

PERMISSION_PRESETS: dict[str, int] = {name: _bits(*attributes) for name, attributes in _PRESET_ATTRIBUTES.items()}


def describe_permissions(value: int) -> list[str]:
    """Return display names for every known permission bit set in ``value``.

    Unknown bits (permissions newer than this module) are omitted.
    """
    return [name for bit, name in PERMISSION_FLAGS if value & bit]
