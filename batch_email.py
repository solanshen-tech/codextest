import argparse
import os
from email.message import EmailMessage
import smtplib

import pandas as pd


def load_template(inline_value: str | None, file_path: str | None) -> str:
    if inline_value:
        return inline_value
    if file_path:
        with open(file_path, "r", encoding="utf-8") as handle:
            return handle.read()
    raise ValueError("Provide either an inline template or a template file.")


def normalize_row(row: dict) -> dict:
    return {str(key).strip(): value for key, value in row.items()}


def build_message(from_addr: str, row: dict, subject_tpl: str, body_tpl: str) -> EmailMessage:
    msg = EmailMessage()
    msg["From"] = from_addr
    msg["To"] = row["email"]
    msg["Subject"] = subject_tpl.format(**row)
    msg.set_content(body_tpl.format(**row))
    return msg


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Send personalized Gmail emails from Excel data.")
    parser.add_argument("--excel", required=True, help="Path to the Excel file.")
    parser.add_argument("--sheet", default=None, help="Excel sheet name (optional).")
    parser.add_argument("--from", dest="from_addr", required=True, help="Gmail address to send from.")
    parser.add_argument(
        "--password-env",
        default="GMAIL_APP_PASSWORD",
        help="Environment variable containing the Gmail app password.",
    )
    parser.add_argument("--subject-template", default=None, help="Inline subject template.")
    parser.add_argument("--subject-template-file", default=None, help="Subject template file.")
    parser.add_argument("--body-template", default=None, help="Inline body template.")
    parser.add_argument("--body-template-file", default=None, help="Body template file.")
    parser.add_argument("--dry-run", action="store_true", help="Print emails without sending.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    subject_tpl = load_template(args.subject_template, args.subject_template_file)
    body_tpl = load_template(args.body_template, args.body_template_file)

    password = os.environ.get(args.password_env)
    if not password:
        raise ValueError(f"Missing Gmail password in environment variable: {args.password_env}")

    data = pd.read_excel(args.excel, sheet_name=args.sheet)
    rows = [normalize_row(row) for row in data.to_dict(orient="records")]

    if not rows:
        print("No rows found in the Excel file.")
        return

    if "email" not in rows[0]:
        raise ValueError("Excel file must include an 'email' column.")

    if args.dry_run:
        for row in rows:
            msg = build_message(args.from_addr, row, subject_tpl, body_tpl)
            print("-" * 40)
            print(msg)
        return

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(args.from_addr, password)
        for row in rows:
            msg = build_message(args.from_addr, row, subject_tpl, body_tpl)
            smtp.send_message(msg)
            print(f"Sent to {row['email']}")


if __name__ == "__main__":
    main()
