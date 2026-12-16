"""Private file storage: S3 in production, MinIO locally (ADR-0027).

Objects are never public. Only Lakio's own code reads them, with the server's
credentials; nothing here hands out links.
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError
from django.conf import settings

# S3 accepts at most 1,000 keys in one delete request.
_DELETE_BATCH = 1000
_CLIENT_CONFIG = Config(
    retries={"total_max_attempts": 3, "mode": "standard"},
    connect_timeout=5,
    read_timeout=30,
    signature_version="s3v4",
)


class StorageError(Exception):
    """File storage could not be reached or refused the request."""


class StorageObjectMissingError(StorageError):
    """The object does not exist."""


def _client() -> Any:
    options: dict[str, Any] = {"region_name": settings.S3_REGION, "config": _CLIENT_CONFIG}
    if settings.S3_ENDPOINT_URL:
        options["endpoint_url"] = settings.S3_ENDPOINT_URL
    if settings.S3_ACCESS_KEY_ID:
        options["aws_access_key_id"] = settings.S3_ACCESS_KEY_ID
        options["aws_secret_access_key"] = settings.S3_SECRET_ACCESS_KEY
    return boto3.client("s3", **options)


def _error_code(exc: ClientError) -> str:
    return str(exc.response.get("Error", {}).get("Code") or "")


def _create_bucket(client: Any) -> None:
    options: dict[str, Any] = {"Bucket": settings.S3_BUCKET_NAME}
    if settings.S3_REGION != "us-east-1":
        options["CreateBucketConfiguration"] = {"LocationConstraint": settings.S3_REGION}
    try:
        client.create_bucket(**options)
    except ClientError as exc:
        if _error_code(exc) not in {"BucketAlreadyOwnedByYou", "BucketAlreadyExists"}:
            raise


def put_object(*, key: str, data: bytes, content_type: str) -> None:
    """Store `data` privately under `key`."""
    client = _client()
    request = {
        "Bucket": settings.S3_BUCKET_NAME,
        "Key": key,
        "Body": data,
        "ContentType": content_type,
    }
    try:
        try:
            client.put_object(**request)
        except ClientError as exc:
            if _error_code(exc) != "NoSuchBucket" or not settings.S3_CREATE_BUCKET:
                raise
            _create_bucket(client)
            client.put_object(**request)
    except (ClientError, BotoCoreError) as exc:
        raise StorageError(type(exc).__name__) from exc


def get_object(*, key: str) -> bytes:
    """Return the bytes stored under `key`."""
    try:
        response = _client().get_object(Bucket=settings.S3_BUCKET_NAME, Key=key)
        return bytes(response["Body"].read())
    except ClientError as exc:
        if _error_code(exc) in {"NoSuchKey", "NoSuchBucket", "404"}:
            raise StorageObjectMissingError(key) from exc
        raise StorageError(type(exc).__name__) from exc
    except BotoCoreError as exc:
        raise StorageError(type(exc).__name__) from exc


def delete_objects(keys: Iterable[str]) -> None:
    """Delete every object in `keys`; a key that is already gone is not an error."""
    wanted = [key for key in keys if key]
    if not wanted:
        return
    client = _client()
    try:
        for start in range(0, len(wanted), _DELETE_BATCH):
            chunk = wanted[start : start + _DELETE_BATCH]
            response = client.delete_objects(
                Bucket=settings.S3_BUCKET_NAME,
                Delete={"Objects": [{"Key": key} for key in chunk], "Quiet": True},
            )
            errors = [e for e in response.get("Errors", []) if e.get("Code") != "NoSuchKey"]
            if errors:
                raise StorageError(str(errors[0].get("Code") or "DeleteFailed"))
    except ClientError as exc:
        if _error_code(exc) == "NoSuchBucket":
            return
        raise StorageError(type(exc).__name__) from exc
    except BotoCoreError as exc:
        raise StorageError(type(exc).__name__) from exc
