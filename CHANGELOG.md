# Changelog

All notable changes to this project will be documented in this file.

## [1.0.1] - 2026-12-08

### Fixed
- Guarded IMAP login and fetching inside `fetch_gmail_messages()` and `main()` so importing `gmail_reader` never connects to Gmail.
- Replaced `pytz` with stdlib `zoneinfo.ZoneInfo("Europe/Kyiv")` and removed hard `tika` dependency in `func.py`.
- Fixed regex raw-string escapes for Python 3.11+ compatibility.

### Added
- Deterministic offline unit tests with mocked IMAP in `tests/test_gmail_reader.py`.
- Runnable offline example in `examples/quickstart.py`.
- `docs/spec.md`, `CHANGELOG.md`, and updated `README.md`.
