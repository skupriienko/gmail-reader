"""Offline unit tests for gmail-reader (no live IMAP or credentials required)."""

from __future__ import annotations

from email.message import EmailMessage
from pathlib import Path
from unittest.mock import MagicMock, patch

import gmail_reader


def _make_sample_email_bytes() -> bytes:
    msg = EmailMessage()
    msg["Subject"] = "Python Weekly Digest"
    msg["From"] = "digest@example.com"
    msg.set_content("Plain fallback body")
    msg.add_alternative(
        """
        <html><body>
          <h1>Top Stories</h1>
          <a href="https://medium.com/@author/a-very-informative-python-article-about-async-123456789?source=email">Read</a>
          <a href="https://towardsdatascience.com/another-deep-dive-into-pandas-and-dataframes-987654321?source=rss">Read 2</a>
          <a href="https://example.com/ignored">Ignored</a>
        </body></html>
        """,
        subtype="html",
    )
    return msg.as_bytes()


def test_parse_email_bytes_extracts_html_and_headers() -> None:
    parsed = gmail_reader.parse_email_bytes(_make_sample_email_bytes())
    assert parsed["subject"] == "Python Weekly Digest"
    assert parsed["from"] == "digest@example.com"
    assert "Top Stories" in parsed["body_text"]


def test_extract_medium_urls_filters_and_strips_source() -> None:
    parsed = gmail_reader.parse_email_bytes(_make_sample_email_bytes())
    urls = gmail_reader.extract_medium_urls([parsed["html"]])
    assert urls == [
        "https://medium.com/@author/a-very-informative-python-article-about-async-123456789",
        "https://towardsdatascience.com/another-deep-dive-into-pandas-and-dataframes-987654321",
    ]


def test_build_emails_dataframe() -> None:
    parsed = gmail_reader.parse_email_bytes(_make_sample_email_bytes())
    df = gmail_reader.build_emails_dataframe([parsed])
    assert list(df.columns) == ["index", "from", "subject", "body_text", "txt"]
    assert df.loc[0, "subject"] == "Python Weekly Digest"


def test_fetch_gmail_messages_with_mocked_imap(tmp_path: Path) -> None:
    raw = _make_sample_email_bytes()
    mock_imap = MagicMock()
    mock_imap.select.return_value = ("OK", [b"1"])
    mock_imap.fetch.return_value = ("OK", [(b"1 (RFC822)", raw)])

    with patch("imaplib.IMAP4_SSL", return_value=mock_imap):
        records = gmail_reader.fetch_gmail_messages(
            "user@example.com", "app-pass", limit=1
        )

    assert len(records) == 1
    assert records[0]["subject"] == "Python Weekly Digest"
    df = gmail_reader.build_emails_dataframe(records)
    out = gmail_reader.create_csv(df, "gmail_test", output_dir=tmp_path)
    assert out.exists()
