# Specification: `gmail-reader`

## Purpose
Connect to Gmail over IMAP4 SSL, parse multipart HTML/plain-text digest messages, extract curated Medium/TowardsDataScience URLs, and export structured UTF-8 CSV datasets.

## Public API (`gmail_reader.py` & `func.py`)
- `parse_email_bytes(raw_bytes: bytes) -> dict[str, str]`
- `extract_medium_urls(html_texts: Sequence[str], *, sites=DEFAULT_SITES, min_length=50) -> list[str]`
- `build_emails_dataframe(records: Sequence[dict[str, str]]) -> pd.DataFrame`
- `fetch_gmail_messages(username: str, password: str, *, limit: int = 20) -> list[dict[str, str]]`
- `main(output_dir: str | Path = "result_csv", limit: int = 20) -> Path`

## Invariants
1. Importing `gmail_reader` or `func` never initiates an IMAP connection or reads credentials.
2. Uses stdlib `zoneinfo` instead of `pytz` and `BeautifulSoup` instead of requiring Apache Tika.
3. Offline unit tests mock `imaplib.IMAP4_SSL` and never require live Gmail credentials.
