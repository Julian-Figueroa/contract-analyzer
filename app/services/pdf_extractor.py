import io

import httpx
from pypdf import PdfReader


def extract_text_from_bytes(pdf_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(pdf_bytes))
    pages = [page.extract_text() or "" for page in reader.pages]
    text = "\n\n".join(pages).strip()
    if not text:
        raise ValueError(
            "No text could be extracted from this PDF. "
            "It may be a scanned document — only text-based PDFs are supported."
        )
    return text


async def download_and_extract(
    media_url: str, account_sid: str, auth_token: str
) -> str:
    async with httpx.AsyncClient() as client:
        response = await client.get(
            media_url,
            auth=httpx.BasicAuth(account_sid, auth_token),
            follow_redirects=True,
            timeout=30.0,
        )
        response.raise_for_status()
    return extract_text_from_bytes(response.content)
