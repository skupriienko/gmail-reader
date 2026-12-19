"""Fetch Gmail digest emails over IMAP and extract clean text and article URLs."""

from __future__ import annotations

import email
import imaplib
import os
import re
from collections.abc import Sequence
from email.header import decode_header
from pathlib import Path

import pandas as pd

from func import cleaning_raw_text, create_csv, htmlToText

DEFAULT_SITES = ("https://medium.com/", "https://towardsdatascience.com")
MAX_URL_SIZE = 50
URL_PATTERN = re.compile(r"https?://[^\s<>\"'\)\]]+")


def _decode_header_value(raw_value: str | None) -> str:
    """Decode an RFC 2047 email header value into a plain UTF-8 string."""
    if not raw_value:
        return ""
    parts: list[str] = []
    for chunk, encoding in decode_header(raw_value):
        if isinstance(chunk, bytes):
            parts.append(chunk.decode(encoding or "utf-8", errors="replace"))
        else:
            parts.append(str(chunk))
    return "".join(parts)


def parse_email_bytes(raw_bytes: bytes) -> dict[str, str]:
    """Parse raw RFC 822 email bytes into subject, sender, html, and plain text."""
    msg = email.message_from_bytes(raw_bytes)
    subject = _decode_header_value(msg.get("Subject"))
    sender = _decode_header_value(msg.get("From"))

    html_body = ""
    plain_body = ""
    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            disposition = str(part.get("Content-Disposition", ""))
            if "attachment" in disposition:
                continue
            payload = part.get_payload(decode=True)
            if not isinstance(payload, bytes):
                continue
            charset = part.get_content_charset() or "utf-8"
            decoded = payload.decode(charset, errors="replace")
            if content_type == "text/html" and not html_body:
                html_body = decoded
            elif content_type == "text/plain" and not plain_body:
                plain_body = decoded
    else:
        payload = msg.get_payload(decode=True)
        if isinstance(payload, bytes):
            charset = msg.get_content_charset() or "utf-8"
            decoded = payload.decode(charset, errors="replace")
            if msg.get_content_type() == "text/html":
                html_body = decoded
            else:
                plain_body = decoded

    body_text = htmlToText(html_body) if html_body else plain_body
    return {
        "from": sender,
        "subject": subject,
        "html": html_body,
        "body_text": body_text,
    }


def extract_medium_urls(
    html_texts: Sequence[str],
    *,
    sites: tuple[str, ...] = DEFAULT_SITES,
    min_length: int = MAX_URL_SIZE,
) -> list[str]:
    """Extract deduplicated article URLs matching ``sites`` from HTML bodies."""
    unique: list[str] = []
    seen: set[str] = set()
    for html in html_texts:
        for raw_url in URL_PATTERN.findall(html):
            cleaned = re.sub(r"\?source.+", "", raw_url)
            if (
                cleaned.startswith(sites)
                and len(cleaned) > min_length
                and cleaned not in seen
            ):
                seen.add(cleaned)
                unique.append(cleaned)
    return unique


def build_emails_dataframe(records: Sequence[dict[str, str]]) -> pd.DataFrame:
    """Convert parsed email records into a cleaned pandas DataFrame."""
    rows = []
    for idx, rec in enumerate(records, start=1):
        cleaned = cleaning_raw_text(rec.get("body_text", ""))
        cleaned = cleaned.lstrip("\t").lstrip("\n")
        rows.append(
            {
                "index": idx,
                "from": rec.get("from", ""),
                "subject": rec.get("subject", ""),
                "body_text": rec.get("body_text", ""),
                "txt": cleaned,
            }
        )
    return pd.DataFrame(rows)


def fetch_gmail_messages(
    username: str,
    password: str,
    *,
    limit: int = 20,
    mailbox: str = "INBOX",
    imap_host: str = "imap.gmail.com",
) -> list[dict[str, str]]:
    """Connect to Gmail IMAP, fetch up to ``limit`` recent messages, and parse them."""
    imap = imaplib.IMAP4_SSL(imap_host)
    try:
        imap.login(username, password)
        status, messages = imap.select(mailbox)
        if status != "OK" or not messages or messages[0] is None:
            return []
        total = int(messages[0])
        stop = max(0, total - limit)
        records: list[dict[str, str]] = []
        for msg_id in range(total, stop, -1):
            _, msg_data = imap.fetch(str(msg_id), "(RFC822)")
            for item in msg_data:
                if isinstance(item, tuple) and len(item) >= 2:
                    records.append(parse_email_bytes(item[1]))
        return records
    finally:
        try:
            imap.close()
        except Exception:  # noqa: BLE001, S110
            pass
        try:
            imap.logout()
        except Exception:  # noqa: BLE001, S110
            pass


def main(output_dir: str | Path = "result_csv", limit: int = 20) -> Path:
    """Fetch recent Gmail messages using ``USERNAME`` and ``PASSWORD`` env vars."""
    username = os.environ.get("USERNAME", "")
    password = os.environ.get("PASSWORD", "")
    if not username or not password:
        raise RuntimeError(
            "Set USERNAME and PASSWORD environment variables to fetch Gmail."
        )
    records = fetch_gmail_messages(username, password, limit=limit)
    df = build_emails_dataframe(records)
    return create_csv(df, "data", output_dir=output_dir)


if __name__ == "__main__":
    main()
