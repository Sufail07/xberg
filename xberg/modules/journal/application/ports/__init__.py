"""Application ports for the journal context."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(slots=True)
class UploadTarget:
    """A presigned upload plus the key to persist on the journal entry."""

    key: str
    upload_url: str
    expires_in: int


class StoragePresigner(Protocol):
    """Generates presigned upload/download URLs and object keys for screenshots."""

    def build_screenshot_key(self, user_id: str, trade_id: str, filename: str) -> str: ...

    def presign_upload(self, key: str, content_type: str | None) -> UploadTarget: ...

    def presign_download(self, key: str) -> str: ...

    def delete(self, key: str) -> None: ...


__all__ = ["StoragePresigner", "UploadTarget"]
