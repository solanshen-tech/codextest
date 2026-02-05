# Batch Gmail Sender

This repo contains a small Python utility to send personalized Gmail messages based on data stored in an Excel file. The script reads each row, substitutes placeholders in a subject/body template, and sends the email.

## Requirements

- Python 3.10+
- A Gmail account with an **App Password** (recommended) or OAuth (not covered here).

Install dependencies:

```bash
pip install -r requirements.txt
```

## Excel format

Create an Excel file with a header row. At minimum, it must include:

- `email` (recipient address)

Any other columns can be referenced in templates. Example:

| email             | first_name | company |
|------------------|------------|---------|
| alice@example.com | Alice      | Acme    |
| bob@example.com   | Bob        | ZenCo   |

## Templates

Templates use Python `str.format` placeholders, so any column name can be referenced:

**Subject template** example:
```
Hello {first_name} from {company}
```

**Body template** example:
```
Hi {first_name},

Thanks for checking out {company}. Let me know if you have questions.
```

## Usage

Set your Gmail app password (recommended) in an environment variable:

```bash
export GMAIL_APP_PASSWORD="your-app-password"
```

Run the script:

```bash
python batch_email.py \
  --excel ./recipients.xlsx \
  --from you@gmail.com \
  --subject-template "Hello {first_name} from {company}" \
  --body-template "Hi {first_name},\n\nThanks for checking out {company}." \
  --dry-run
```

Remove `--dry-run` to actually send emails.

### Template files

You can also load templates from files:

```bash
python batch_email.py \
  --excel ./recipients.xlsx \
  --from you@gmail.com \
  --subject-template-file ./templates/subject.txt \
  --body-template-file ./templates/body.txt
```

## Notes

- Gmail requires an **App Password** when 2FA is enabled. Create one in your Google Account security settings.
- For safety, start with `--dry-run` to confirm output.
