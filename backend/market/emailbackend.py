import requests
from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend


class BrevoEmailBackend(BaseEmailBackend):
    """Sends email through Brevo's HTTPS API (works on hosts that block SMTP)."""

    def send_messages(self, email_messages):
        sent = 0
        for m in email_messages:
            r = requests.post(
                "https://api.brevo.com/v3/smtp/email",
                headers={"api-key": settings.BREVO_API_KEY, "accept": "application/json",
                         "content-type": "application/json"},
                json={"sender": {"name": settings.BREVO_SENDER_NAME, "email": settings.BREVO_SENDER_EMAIL},
                      "to": [{"email": t} for t in m.to],
                      "subject": m.subject, "textContent": m.body},
                timeout=20,
            )
            if r.status_code < 300:
                sent += 1
            elif not self.fail_silently:
                raise RuntimeError(f"Brevo error {r.status_code}: {r.text}")
        return sent