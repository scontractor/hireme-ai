"""
Object storage service — wraps MinIO / S3-compatible storage.
"""

import io
import uuid
from datetime import timedelta

import aiobotocore.session

from app.core.config import get_settings

settings = get_settings()


class StorageService:
    def __init__(self):
        self._session = aiobotocore.session.get_session()

    def _client(self):
        protocol = "https" if settings.minio_use_ssl else "http"
        return self._session.create_client(
            "s3",
            endpoint_url=f"{protocol}://{settings.minio_endpoint}",
            aws_access_key_id=settings.minio_access_key,
            aws_secret_access_key=settings.minio_secret_key,
            region_name="us-east-1",
        )

    async def upload_pdf(self, pdf_bytes: bytes, filename: str | None = None) -> str:
        """Upload PDF bytes and return a public URL."""
        if not filename:
            filename = f"{uuid.uuid4()}.pdf"

        async with self._client() as client:
            await client.put_object(
                Bucket=settings.minio_bucket_pdfs,
                Key=filename,
                Body=pdf_bytes,
                ContentType="application/pdf",
            )

        protocol = "https" if settings.minio_use_ssl else "http"
        return f"{protocol}://{settings.minio_endpoint}/{settings.minio_bucket_pdfs}/{filename}"

    async def upload_latex(self, latex_source: str, filename: str | None = None) -> str:
        """Upload LaTeX source and return the key."""
        if not filename:
            filename = f"{uuid.uuid4()}.tex"

        async with self._client() as client:
            await client.put_object(
                Bucket=settings.minio_bucket_cvs,
                Key=filename,
                Body=latex_source.encode("utf-8"),
                ContentType="text/x-tex",
            )

        return filename

    async def get_latex(self, key: str) -> str:
        """Retrieve LaTeX source by key."""
        async with self._client() as client:
            resp = await client.get_object(Bucket=settings.minio_bucket_cvs, Key=key)
            async with resp["Body"] as stream:
                data = await stream.read()
        return data.decode("utf-8")
