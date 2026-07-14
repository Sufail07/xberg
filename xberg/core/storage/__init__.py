"""Object storage over an S3-compatible backend (MinIO locally, S3 in prod).

Uses **presigned URLs** so browsers upload/download objects directly to the
storage service, keeping large binary payloads (chart screenshots) off the API
process entirely — the scalable pattern. The API only ever hands out short-lived
signed URLs and stores object *keys*, never the bytes.

boto3's client is created lazily and cached; presigning is a local HMAC
operation (no network), so URL generation works even when MinIO is unreachable.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from functools import lru_cache

import boto3
from botocore.client import BaseClient, Config

from xberg.core.config import settings

# Presigned URL lifetimes (seconds).
UPLOAD_URL_TTL = 900  # 15 min to complete an upload
DOWNLOAD_URL_TTL = 3600  # 1 h to view a screenshot


@dataclass(slots=True)
class PresignedUpload:
    """A presigned PUT plus the object key to persist against the entity."""

    key: str
    upload_url: str
    expires_in: int


@lru_cache(maxsize=1)
def _client() -> BaseClient:
    """Return a cached boto3 S3 client pointed at the configured endpoint."""
    scheme = "https" if settings.STORAGE_SECURE else "http"
    return boto3.client(
        "s3",
        endpoint_url=f"{scheme}://{settings.STORAGE_ENDPOINT}",
        aws_access_key_id=settings.STORAGE_ACCESS_KEY,
        aws_secret_access_key=settings.STORAGE_SECRET_KEY,
        region_name=settings.STORAGE_REGION,
        config=Config(signature_version="s3v4"),
    )


class StorageService:
    """Thin facade over S3-compatible object storage."""

    def __init__(self, bucket: str | None = None) -> None:
        self._bucket = bucket or settings.STORAGE_BUCKET

    def build_key(self, *, prefix: str, filename: str) -> str:
        """Compose a collision-resistant object key under a logical prefix."""
        safe = filename.rsplit("/", 1)[-1].replace("..", "").strip() or "file"
        return f"{prefix.strip('/')}/{uuid.uuid4().hex}_{safe}"

    def presign_upload(
        self, key: str, *, content_type: str | None = None, ttl: int = UPLOAD_URL_TTL
    ) -> PresignedUpload:
        """Generate a presigned PUT URL for a client-side upload."""
        params: dict[str, str] = {"Bucket": self._bucket, "Key": key}
        if content_type:
            params["ContentType"] = content_type
        url = _client().generate_presigned_url(
            "put_object", Params=params, ExpiresIn=ttl
        )
        return PresignedUpload(key=key, upload_url=url, expires_in=ttl)

    def presign_download(self, key: str, *, ttl: int = DOWNLOAD_URL_TTL) -> str:
        """Generate a presigned GET URL to view/download an object."""
        return _client().generate_presigned_url(
            "get_object",
            Params={"Bucket": self._bucket, "Key": key},
            ExpiresIn=ttl,
        )

    def delete(self, key: str) -> None:
        """Delete an object (best-effort; used on journal screenshot removal)."""
        _client().delete_object(Bucket=self._bucket, Key=key)

    def ensure_bucket(self) -> None:
        """Create the bucket if it does not exist (idempotent; startup/ops use)."""
        client = _client()
        buckets = {b["Name"] for b in client.list_buckets().get("Buckets", [])}
        if self._bucket not in buckets:
            client.create_bucket(Bucket=self._bucket)


def get_storage_service() -> StorageService:
    """Return a StorageService for the default bucket."""
    return StorageService()


__all__ = [
    "DOWNLOAD_URL_TTL",
    "UPLOAD_URL_TTL",
    "PresignedUpload",
    "StorageService",
    "get_storage_service",
]
