"""Runnable offline quickstart for gmail-reader."""

from email.message import EmailMessage
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import gmail_reader  # noqa: E402


def main() -> None:
    msg = EmailMessage()
    msg["Subject"] = "Medium Python Digest"
    msg["From"] = "noreply@medium.com"
    msg.add_alternative(
        '<html><body><p>Featured:</p>'
        '<a href="https://medium.com/@dev/clean-python-architecture-patterns-for-2026-123456?source=digest">Link</a>'
        "</body></html>",
        subtype="html",
    )
    record = gmail_reader.parse_email_bytes(msg.as_bytes())
    urls = gmail_reader.extract_medium_urls([record["html"]])
    df = gmail_reader.build_emails_dataframe([record])
    print("Subject:", df.loc[0, "subject"])
    print("Extracted URLs:", urls)


if __name__ == "__main__":
    main()
