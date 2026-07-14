"""JournalService — trade journaling, screenshot uploads and tag management.

Enforces that a journal/tag operation targets a trade owned by the caller.
Screenshots are stored as object keys; the service converts them to short-lived
presigned GET URLs on read and issues presigned PUT URLs on upload request, so
image bytes never pass through the API.
"""

from __future__ import annotations

import uuid

from xberg.modules.journal.application.dto import (
    CreateTagCommand,
    JournalView,
    ScreenshotUploadRequest,
    ScreenshotUploadTarget,
    ScreenshotView,
    TagView,
    UpsertJournalCommand,
)
from xberg.modules.journal.application.ports import StoragePresigner
from xberg.modules.journal.domain.events import (
    JournalEntryUpserted,
    TradeTagsChanged,
)
from xberg.modules.journal.domain.exceptions import (
    DuplicateTagError,
    InvalidScreenshotError,
    JournalEntryNotFoundError,
    TagNotFoundError,
)
from xberg.modules.journal.domain.repositories import (
    JournalRepository,
    TagRepository,
)
from xberg.modules.journal.infrastructure.models import JournalEntry, Tag
from xberg.modules.trades.domain.exceptions import TradeNotFoundError

_ALLOWED_IMAGE_TYPES = {"image/png", "image/jpeg", "image/webp", "image/gif"}
_MAX_RATING = 5


class JournalService:
    """Application service for journaling and tags."""

    def __init__(
        self,
        *,
        journals: JournalRepository,
        tags: TagRepository,
        storage: StoragePresigner,
    ) -> None:
        self._journals = journals
        self._tags = tags
        self._storage = storage

    # -- Journal -------------------------------------------------------------
    async def upsert(
        self, user_id: uuid.UUID, trade_id: uuid.UUID, cmd: UpsertJournalCommand
    ) -> JournalView:
        if not await self._journals.trade_belongs_to_user(user_id, trade_id):
            raise TradeNotFoundError()
        if cmd.rating is not None and not (1 <= cmd.rating <= _MAX_RATING):
            raise InvalidScreenshotError(f"Rating must be 1-{_MAX_RATING}.")

        entry = await self._journals.get_by_trade(user_id, trade_id)
        if entry is None:
            entry = JournalEntry(trade_id=trade_id, user_id=user_id)
            await self._journals.add(entry)

        if cmd.notes is not None:
            entry.notes = cmd.notes
        if cmd.emotion is not None:
            entry.emotion = cmd.emotion or None
        if cmd.market_condition is not None:
            entry.market_condition = cmd.market_condition or None
        if cmd.rating is not None:
            entry.rating = cmd.rating
        if cmd.confluences_met is not None:
            entry.confluences_met = cmd.confluences_met
        if cmd.tradingview_url is not None:
            entry.tradingview_url = cmd.tradingview_url or None
        if cmd.screenshot_keys is not None:
            entry.screenshots = cmd.screenshot_keys

        await self._journals.flush()
        _ = JournalEntryUpserted(entry_id=entry.id, trade_id=trade_id, user_id=user_id)
        return self._journal_view(entry)

    async def get(self, user_id: uuid.UUID, trade_id: uuid.UUID) -> JournalView:
        entry = await self._journals.get_by_trade(user_id, trade_id)
        if entry is None:
            raise JournalEntryNotFoundError()
        return self._journal_view(entry)

    async def request_screenshot_upload(
        self, user_id: uuid.UUID, trade_id: uuid.UUID, req: ScreenshotUploadRequest
    ) -> ScreenshotUploadTarget:
        """Issue a presigned PUT URL for a chart screenshot."""
        if not await self._journals.trade_belongs_to_user(user_id, trade_id):
            raise TradeNotFoundError()
        if req.content_type and req.content_type not in _ALLOWED_IMAGE_TYPES:
            raise InvalidScreenshotError(
                f"Unsupported image type: {req.content_type}."
            )
        key = self._storage.build_screenshot_key(str(user_id), str(trade_id), req.filename)
        target = self._storage.presign_upload(key, req.content_type)
        return ScreenshotUploadTarget(
            key=target.key, upload_url=target.upload_url, expires_in=target.expires_in
        )

    # -- Tags ----------------------------------------------------------------
    async def list_tags(self, user_id: uuid.UUID) -> list[TagView]:
        return [self._tag_view(t) for t in await self._tags.list_for_user(user_id)]

    async def create_tag(self, user_id: uuid.UUID, cmd: CreateTagCommand) -> TagView:
        name = cmd.name.strip()
        if await self._tags.get_by_name(user_id, name) is not None:
            raise DuplicateTagError(f"Tag '{name}' already exists.")
        tag = Tag(user_id=user_id, name=name, category=cmd.category, color=cmd.color)
        await self._tags.add(tag)
        await self._tags.flush()
        return self._tag_view(tag)

    async def delete_tag(self, user_id: uuid.UUID, tag_id: uuid.UUID) -> None:
        tag = await self._tags.get(user_id, tag_id)
        if tag is None:
            raise TagNotFoundError()
        await self._tags.delete(tag)
        await self._tags.flush()

    async def tags_for_trade(
        self, user_id: uuid.UUID, trade_id: uuid.UUID
    ) -> list[TagView]:
        if not await self._tags.trade_belongs_to_user(user_id, trade_id):
            raise TradeNotFoundError()
        return [self._tag_view(t) for t in await self._tags.tags_for_trade(user_id, trade_id)]

    async def set_trade_tags(
        self, user_id: uuid.UUID, trade_id: uuid.UUID, tag_ids: list[uuid.UUID]
    ) -> list[TagView]:
        """Replace the tags on a trade, validating every tag is owned by the user."""
        if not await self._tags.trade_belongs_to_user(user_id, trade_id):
            raise TradeNotFoundError()
        # Validate ownership of each supplied tag.
        for tag_id in tag_ids:
            if await self._tags.get(user_id, tag_id) is None:
                raise TagNotFoundError(f"Tag {tag_id} not found.")
        await self._tags.set_trade_tags(trade_id, tag_ids)
        await self._tags.flush()
        _ = TradeTagsChanged(trade_id=trade_id, user_id=user_id, tag_count=len(tag_ids))
        return await self.tags_for_trade(user_id, trade_id)

    # -- projections ---------------------------------------------------------
    def _journal_view(self, entry: JournalEntry) -> JournalView:
        screenshots = [
            ScreenshotView(key=key, url=self._storage.presign_download(key))
            for key in (entry.screenshots or [])
        ]
        return JournalView(
            id=entry.id,
            trade_id=entry.trade_id,
            notes=entry.notes,
            emotion=entry.emotion,
            market_condition=entry.market_condition,
            rating=entry.rating,
            confluences_met=list(entry.confluences_met or []),
            tradingview_url=entry.tradingview_url,
            screenshots=screenshots,
            created_at=entry.created_at,
            updated_at=entry.updated_at,
        )

    @staticmethod
    def _tag_view(tag: Tag) -> TagView:
        return TagView(id=tag.id, name=tag.name, category=tag.category, color=tag.color)


__all__ = ["JournalService"]
