# `gmail-reader` Architecture

`gmail-reader` is a lightweight Python `3.11+` heritage utility that connects to Gmail over SSL IMAP (`imap.gmail.com`), decodes multipart `RFC822` messages and RFC 2047 headers, strips `<script>`/`<style>` noise via `BeautifulSoup` (`lxml`), extracts clean deduplicated article URLs (Medium, Towards Data Science) without `?source=` tracking parameters, and exports structured UTF-8 CSVs.

## 1. IMAP Fetch & MIME Extraction Pipeline

```text
  Gmail Inbox (IMAP4_SSL: imap.gmail.com)  |  Offline raw_rfc822_bytes
                    |                                |
                    v                                v
        fetch_gmail_messages()              parse_email_bytes()
        (App Password, guaranteed           (RFC 2047 From/Subject +
         close() / logout() cleanup)         multipart text/html & text/plain)
                    |                                |
                    +---------------+----------------+
                                    |
                                    v
             func.htmlToText() [BeautifulSoup + lxml strip]
             + extract_medium_urls() [strip ?source= & dedup]
                                    |
                                    v
                        Structured UTF-8 CSV Export
```

## 2. Core Components & Real Artifact Surface

| Symbol / File | Responsibility | Key Detail |
| :--- | :--- | :--- |
| `gmail_reader.py` | Main IMAP runner & CLI entrypoint | Reads `USERNAME` / `PASSWORD` env vars |
| `fetch_gmail_messages()` | SSL IMAP fetcher (`imap.gmail.com`) | Guaranteed `close()`/`logout()` cleanup |
| `parse_email_bytes(raw_bytes)` | Offline `RFC822` MIME decoder | Handles RFC 2047 headers & multipart bodies |
| `extract_medium_urls(html_list)` | Domain-matched URL extractor | Deduplicates & strips `?source=` tracking |
| `func.htmlToText()` | HTML-to-text sanitizer | Removes `<script>` and `<style>` via `BeautifulSoup` |
| `examples/quickstart.py` | Offline verification script | Runs with zero Gmail credentials required |

## 3. AIAG-VDA FMEA Controls

| Failure Mode | Potential Effect | Severity | Detection / Control | Mitigation |
| :--- | :--- | :-: | :--- | :--- |
| Workspace blocks raw IMAP password | Auth failure | High | Documented in `When NOT to Use` | Use Gmail REST API + OAuth2 |
| Hardcoded `USERNAME`/`PASSWORD` | Credential leak | Critical | Env-var-only configuration | Never commit credentials |
| Tracking params (`?source=...`) | Duplicate URLs in CSV | Low | `extract_medium_urls()` strip | Canonical deduplication |
| Unclosed IMAP socket on exception | Server rate-limit / hang | Medium | Guaranteed `close()`/`logout()` | Proper cleanup block |
| Script/style HTML tags leak | Noisy body text | Medium | `BeautifulSoup` (`lxml`) strip | Remove scripts/styles |
| RFC 2047 encoded Subject/From | Garbled UTF-8 headers | Medium | Standard MIME header decoding | Normalize to Unicode strings |

## 4. Operational Notes

- Run `python examples/quickstart.py` offline to verify parsing and URL extraction without credentials.
- Pass `USERNAME` and `PASSWORD` (16-character Google App Password) strictly via environment variables for live runs.
- Keep `imap.gmail.com` connections scoped to `readonly` or minimal fetch counts when archiving digests.
- Preserve UTF-8 encoding across all exported CSV files.

## 5. Related Documentation

- [README.md](../README.md) — Quickstart, programmatic usage, and license.
- [COMPETITIVE_RESEARCH.md](COMPETITIVE_RESEARCH.md) — Comparison vs `imap-tools` and `google-api-python-client` (Gmail REST API).

## 6. Extension Boundaries

- Do **not** use raw IMAP password auth on Google Workspace accounts enforcing OAuth 2.0; migrate to **`google-api-python-client`**.
- Do **not** commit App Passwords, OAuth `credentials.json`, or `token.json` files to Git.
- Keep `examples/quickstart.py` strictly offline and credential-free.
- Maintain clean separation between IMAP transport (`fetch_gmail_messages`) and pure MIME parsing (`parse_email_bytes`).
- Document any new target digest domains explicitly when extending URL extractors.
- Verify Python `3.11+` compatibility before each maintenance update.
- Preserve guaranteed `close()`/`logout()` teardown on error paths.
- Keep `BeautifulSoup` (`lxml`) tag stripping clean against malformed newsletter HTML.
- Keep this heritage repository lightweight and easy to run as a standalone reference.
- Re-check `examples/quickstart.py` after any dependency update.
- Archive CSV exports outside Git when processing personal inboxes.
- Note that modern Python IMAP projects typically adopt **`imap-tools`** for cleaner high-level ergonomics.

## Verification Checklist

- Confirm `python examples/quickstart.py` passes offline with zero credentials.
- Confirm `parse_email_bytes()` decodes RFC 2047 headers cleanly to Unicode.
- Confirm `extract_medium_urls()` strips `?source=` tracking parameters deterministically.
- Confirm `fetch_gmail_messages()` executes `close()`/`logout()` on every exit path.
- Keep all credentials strictly inside environment variables (`USERNAME`, `PASSWORD`).
