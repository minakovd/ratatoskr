"""Resolve per-topic project roots to working directories.

The ``project_roots`` config maps a topic to a directory the CLI should run
in instead of the shared workspace. Keys are matched in priority order:

1. the human-readable topic name (as shown in Telegram),
2. ``"<chat_id>:<topic_id>"`` — disambiguates equal topic ids across chats,
3. ``"<topic_id>"`` — plain topic id.

When no key matches — including DMs and the General topic, where there is
no topic id at all — the optional ``default_project_root`` is used as a
fallback, so an agent can run in one directory everywhere (e.g. a sub-agent
acting as a role bot with its own ``CLAUDE.md``). Without a default the CLI
stays in the shared workspace.

Security note: topic NAMES are set by anyone with Telegram's "Manage Topics"
right, so in multi-admin groups a name key can be claimed by renaming an
unrelated topic. Prefer ``"<chat_id>:<topic_id>"`` keys for sensitive roots.
The default root applies to every chat the agent accepts, DMs included, so
it must be a directory that is safe for all of the agent's allowed users.
"""

from __future__ import annotations

import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def resolve_project_root(
    roots: dict[str, str],
    *,
    chat_id: int,
    topic_id: int | None,
    topic_name: str | None,
    default: str | None = None,
) -> str | None:
    """Return the resolved project root for a request, or ``None``.

    Candidate keys are tried in priority order: *topic_name*, then
    ``"{chat_id}:{topic_id}"``, then ``str(topic_id)``. The first key present
    in *roots* whose path (after ``~`` expansion) is an existing directory
    wins; its absolute resolved path is returned. A configured path that does
    not exist logs a warning and the search continues with lower-priority
    keys.

    When no key matches — *roots* is empty, *topic_id* is ``None`` (DM /
    General topic), or no candidate points at an existing directory — the
    *default* directory (``~`` expanded) is used when given and existing. A
    *default* that does not exist logs a warning and is ignored.

    Returns ``None`` when neither a key nor the default applies, i.e. the CLI
    should keep the shared workspace.
    """
    matched = _match_topic_key(roots, chat_id=chat_id, topic_id=topic_id, topic_name=topic_name)
    if matched is not None:
        return matched
    if default is None:
        return None
    path = Path(default).expanduser()
    if path.is_dir():
        resolved = str(path.resolve())
        logger.info("project_roots default -> %s", resolved)
        return resolved
    logger.warning("default_project_root points to non-existent directory: %s", default)
    return None


def _match_topic_key(
    roots: dict[str, str],
    *,
    chat_id: int,
    topic_id: int | None,
    topic_name: str | None,
) -> str | None:
    """Return the first ``project_roots`` key match for a topic, or ``None``."""
    if not roots or topic_id is None:
        return None

    candidates: list[str] = []
    if topic_name:
        candidates.append(topic_name)
    candidates.append(f"{chat_id}:{topic_id}")
    candidates.append(str(topic_id))

    for key in candidates:
        raw = roots.get(key)
        if raw is None:
            continue
        path = Path(raw).expanduser()
        if path.is_dir():
            resolved = str(path.resolve())
            logger.info("project_roots matched key=%r -> %s", key, resolved)
            return resolved
        logger.warning("project_roots[%r] points to non-existent directory: %s", key, raw)
    return None
