"""Infrastructure adapters for the journal context."""

from __future__ import annotations

from xberg.core.storage import StorageService
from xberg.modules.journal.application.ports import UploadTarget

_SCREENSHOT_PREFIX = "screenshots"


class StorageScreenshotPresigner:
    """Implements the journal ``StoragePresigner`` port over ``core/storage``."""

    def __init__(self, storage: StorageService) -> None:
        self._storage = storage

    def build_screenshot_key(self, user_id: str, trade_id: str, filename: str) -> str:
        return self._storage.build_key(
            prefix=f"{_SCREENSHOT_PREFIX}/{user_id}/{trade_id}", filename=filename
        )

    def presign_upload(self, key: str, content_type: str | None) -> UploadTarget:
        result = self._storage.presign_upload(key, content_type=content_type)
        return UploadTarget(
            key=result.key, upload_url=result.upload_url, expires_in=result.expires_in
        )

    def presign_download(self, key: str) -> str:
        return self._storage.presign_download(key)

    def delete(self, key: str) -> None:
        self._storage.delete(key)


__all__ = ["StorageScreenshotPresigner"]
