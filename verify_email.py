import os
import django
from django.core.mail import send_mail
from django.conf import settings

# Setup Django environment
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "infrastructure.config.settings")
django.setup()


def test_email_config():
    print(f"DEBUG: {settings.DEBUG}")
    print(f"EMAIL_PORT type: {type(settings.EMAIL_PORT)}")
    print(f"EMAIL_USE_TLS type: {type(settings.EMAIL_USE_TLS)}")
    print(f"DEFAULT_FROM_EMAIL: {settings.DEFAULT_FROM_EMAIL}")

    try:
        # We use a dummy email to see if it even tries to connect without crashing
        # Note: This might still fail if SMTP credentials are invalid, but it should NOT raise a 500-level type error inside Django.
        print("Attempting to send a test email...")
        send_mail(
            subject="Test Email Configuration",
            message="This is a test email to verify Django email configuration.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=["test@example.com"],
            fail_silently=False,
        )
        print(
            "Email send command executed successfully (connection might still depend on real credentials)."
        )
    except Exception as e:
        print(f"Caught expected or unexpected exception: {type(e).__name__}: {e}")


if __name__ == "__main__":
    test_email_config()
