"""How messages leave KWELI. Changing a provider means changing only this file."""

import logging
import smtplib
import ssl
from email.message import EmailMessage
from html import escape

from app.core.config import get_settings
from app.modules.notifications.templates import Email

logger = logging.getLogger("kweli.sms")

PAGE = """<!doctype html><html lang="en"><body style="margin:0;background:#f7f6f2;color:#03170f;\
font-family:Arial,sans-serif;font-size:16px;line-height:1.6"><div style="max-width:560px;margin:auto">\
<div style="background:#03170f;color:#d4af6a;padding:20px 24px;font-family:Georgia,serif;font-size:24px;\
letter-spacing:3px">KWELI</div><div style="padding:24px">{body}</div></div></body></html>"""
BUTTON = """<p><a href="{link}" style="display:inline-block;background:#0b3a26;color:#ffffff;\
padding:12px 20px;border-radius:4px;text-decoration:none;font-weight:bold">{label}</a></p>"""


def build_email(to: str, content: Email) -> EmailMessage:
    """Every email has a plain version and a designed version."""
    text = "\n\n".join(content.paragraphs)
    html = "".join(f"<p>{escape(paragraph)}</p>" for paragraph in content.paragraphs)
    if content.button:
        label, link = content.button
        text += f"\n\n{label}:\n{link}"
        html += BUTTON.format(link=escape(link), label=escape(label))
    message = EmailMessage()
    message["Subject"] = content.subject
    message["From"] = get_settings().email_from
    message["To"] = to
    message.set_content(text + "\n\nKWELI\n")
    message.add_alternative(PAGE.format(body=html), subtype="html")
    return message


def send_email(to: str, content: Email) -> None:
    settings = get_settings()
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as server:
        if not settings.is_local:
            server.starttls(context=ssl.create_default_context())
        if settings.smtp_username:
            server.login(settings.smtp_username, settings.smtp_password.get_secret_value())
        server.send_message(build_email(to, content))


def send_sms(to: str, text: str) -> None:
    if not get_settings().is_local:
        raise RuntimeError("No SMS provider has been set up")
    # Development only: the message appears in the API's log instead of on a phone
    logger.warning("SMS to %s: %s", to, text)
