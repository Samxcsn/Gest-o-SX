from django.conf import settings
from django.core.checks import Error, register, Tags


@register(Tags.security, deploy=True)
def check_production_email_configuration(app_configs, **kwargs):
    if settings.DEBUG:
        return []
    missing = [
        name
        for name, value in (
            ("EMAIL_HOST", settings.EMAIL_HOST),
            ("EMAIL_HOST_USER", settings.EMAIL_HOST_USER),
            ("EMAIL_HOST_PASSWORD", settings.EMAIL_HOST_PASSWORD),
            (
                "EMAIL_BACKEND",
                settings.EMAIL_BACKEND
                if settings.EMAIL_BACKEND
                == "django.core.mail.backends.smtp.EmailBackend"
                else "",
            ),
            (
                "DEFAULT_FROM_EMAIL",
                ""
                if "example.com" in settings.DEFAULT_FROM_EMAIL
                else settings.DEFAULT_FROM_EMAIL,
            ),
            (
                "FRONTEND_URL (HTTPS)",
                settings.FRONTEND_URL
                if settings.FRONTEND_URL.startswith("https://")
                else "",
            ),
        )
        if not value
    ]
    if missing:
        return [
            Error(
                "Configure SMTP credentials before enabling production account verification and password recovery.",
                hint="Missing environment variables: " + ", ".join(missing),
                id="core.E001",
            )
        ]
    if settings.FRONTEND_URL not in settings.CORS_ALLOWED_ORIGINS:
        return [
            Error(
                "The production frontend origin must appear in both CORS_ALLOWED_ORIGINS and CSRF_TRUSTED_ORIGINS.",
                hint="Set both values to the exact HTTPS FRONTEND_URL origin.",
                id="core.E002",
            )
        ]
    if settings.FRONTEND_URL not in settings.CSRF_TRUSTED_ORIGINS:
        return [
            Error(
                "The production frontend origin must appear in both CORS_ALLOWED_ORIGINS and CSRF_TRUSTED_ORIGINS.",
                hint="Set both values to the exact HTTPS FRONTEND_URL origin.",
                id="core.E002",
            )
        ]
    return []
