"""Shared parsing, HTTP, timestamp, and CSV utilities for gmail-reader."""

from __future__ import annotations

import datetime
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
from bs4 import BeautifulSoup

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "uk-UA,uk;q=0.9,en-US;q=0.8,en;q=0.7",
}


def create_timestamp(now: datetime.datetime | None = None) -> str:
    """Return a ``DD-MM-YYYY_HH-MM`` timestamp in the Europe/Kyiv timezone."""
    utc_now = now or datetime.datetime.now(tz=datetime.UTC)
    if utc_now.tzinfo is None:
        utc_now = utc_now.replace(tzinfo=datetime.UTC)
    kyiv_now = utc_now.astimezone(ZoneInfo("Europe/Kyiv"))
    return kyiv_now.strftime("%d-%m-%Y_%H-%M")


def create_csv(
    df: pd.DataFrame,
    filename: str,
    output_dir: str | Path = "result_csv",
    timestamp: str | None = None,
) -> Path:
    """Write ``df`` to a timestamped CSV file under ``output_dir`` and return its path."""
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    file_timestamp = timestamp or create_timestamp()
    out_path = out_dir / f"{filename}_{file_timestamp}.csv"
    df.to_csv(out_path, index=False, encoding="utf-8")
    return out_path


def url_request(url: str, timeout: int = 15) -> str:
    """Fetch UTF-8 content from ``url`` with an explicit timeout."""
    request = urllib.request.Request(url, headers=DEFAULT_HEADERS)
    with urllib.request.urlopen(request, timeout=timeout) as response:  # nosec B310
        status_code = getattr(response, "status", 200)
        if not (200 <= status_code < 300):
            raise RuntimeError(f"Unexpected HTTP status {status_code} for {url}")
        return response.read().decode("utf-8", errors="replace")


def cleaning_raw_text(text_strings: str) -> str:
    """Normalize whitespace, repeated newlines, and dash runs in extracted text."""
    safe_text = str(text_strings).encode("utf-8", errors="ignore").decode("utf-8")
    clean_text = safe_text.replace("\nn", "\n").replace("\nnn", "\n")
    for seq in ("\n\n\n\n\n", "\n\n\n\n", "\n\n\n", "\n\n"):
        clean_text = clean_text.replace(seq, "\n")
    for dashes in ("-----", "----", "---"):
        clean_text = clean_text.replace(dashes, "-")
    return "".join(clean_text.split("\n", 1))


def htmlToText(html: str) -> str:
    """Strip non-content HTML tags and return plain text."""
    soup = BeautifulSoup(html, "lxml")
    for element in soup(["style", "script", "meta", "[document]", "head", "title"]):
        element.extract()
    return soup.get_text()


def read_html(filename: str | Path) -> dict[str, object]:
    """Read a local HTML file and extract plain text."""
    raw = Path(filename).read_text(encoding="utf-8", errors="replace")
    return {"metadata": {}, "content": htmlToText(raw)}


def read_html_files(paths: list[str | Path] | None = None) -> list[str]:
    """Read and clean a list of local HTML files."""
    results: list[str] = []
    if not paths:
        return results
    for i, file_path in enumerate(paths):
        try:
            parsed = read_html(file_path)
            results.append(cleaning_raw_text(str(parsed.get("content", ""))))
        except Exception:  # noqa: BLE001
            print(f"Something is wrong with reading HTML file #{i}")
    return results
