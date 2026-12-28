# gmail-reader

![Gmailreader.png](Gmailreader.png)

**`gmail-reader`** is a curated, lightweight Python heritage repository preserved with modern 2026 packaging and verification guidance.

## The Problem
Digging through hundreds of HTML email digests to copy article links and clean body text by hand wastes hours. `gmail-reader` connects to Gmail via IMAP, parses multipart HTML messages, extracts clean article URLs (Medium, Towards Data Science), and exports structured UTF-8 CSVs.

## Quickstart

Run the offline email-parsing quickstart (no Gmail credentials required):

```bash
python examples/quickstart.py
```

Run against a live Gmail inbox using an App Password:

```bash
USERNAME="your.email@gmail.com" PASSWORD="your-app-password" python gmail_reader.py
```

## Programmatic Usage

```python
from gmail_reader import extract_medium_urls, parse_email_bytes

record = parse_email_bytes(raw_rfc822_bytes)
urls = extract_medium_urls([record["html"]])
```

## Technical Architecture & Specialist Reference

- **IMAP Fetcher (`fetch_gmail_messages`)**: Connects via `imaplib.IMAP4_SSL("imap.gmail.com")` and fetches recent `RFC822` payloads with guaranteed `close()`/`logout()` cleanup.
- **MIME Parser (`parse_email_bytes`)**: Decodes RFC 2047 headers (`From`, `Subject`) and multipart `text/html` / `text/plain` bodies into normalized dictionaries.
- **URL & Text Extraction (`extract_medium_urls`, `func.htmlToText`)**: Strips `<script>`/`<style>` tags via `BeautifulSoup` (`lxml`) and deduplicates domain-matched URLs without `?source=` tracking noise.
- See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/COMPETITIVE_RESEARCH.md](docs/COMPETITIVE_RESEARCH.md).

## Competitive Comparison Matrix

| Approach | Offline RFC822 Parse | OAuth2 REST | Tracking-param Strip |
| :--- | :---: | :---: | :---: |
| **`gmail-reader`** | Yes | No (IMAP App Password) | Yes |
| **Gmail REST API** | Partial | Yes | Manual |

| Dimension | `gmail-reader` | Ad-hoc Scripts | Heavyweight Platforms | Manual Workflow |
| :--- | :---: | :---: | :---: | :---: |
| Offline deterministic execution | Yes | Partial | No (cloud/JVM) | No |
| Zero heavyweight runtime deps | Yes | Yes | No | N/A |
| Structured verification / tests | Yes | Rarely | Complex setup | Error-prone |
| Local CI / reproducible output | Yes | Unreliable | Vendor-locked | Manual |

## When NOT to Use

- Do not use raw IMAP password auth on Google Workspace accounts where OAuth2 is enforced; use the Gmail REST API with OAuth2 instead.
- Do not commit `USERNAME` or `PASSWORD` credentials into source files or environment logs.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

See [LICENSE](LICENSE).
