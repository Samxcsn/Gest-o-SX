import pytest
from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.test import override_settings
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from rest_framework.test import APIClient

from apps.audit.models import AuditEvent
from apps.tenants.models import Membership, Tenant
from apps.users.models import User


@pytest.mark.django_db
def test_tenant_list_only_returns_memberships():
    user = User.objects.create_user(
        email="one@example.com", password="strong-password-123"
    )
    first = Tenant.objects.create(legal_name="Empresa Um")
    second = Tenant.objects.create(legal_name="Empresa Dois")
    Membership.objects.create(user=user, tenant=first, role="owner")
    client = APIClient()
    client.force_authenticate(user)
    response = client.get("/api/tenants/")
    assert response.status_code == 200
    assert str(first.id) in str(response.data)
    assert str(second.id) not in str(response.data)


@pytest.mark.django_db
def test_tenant_creation_assigns_owner_and_audits():
    user = User.objects.create_user(
        email="owner@example.com", password="strong-password-123"
    )
    client = APIClient()
    client.force_authenticate(user)
    response = client.post(
        "/api/tenants/",
        {"legal_name": "Nova Empresa", "segment": "varejo"},
        format="json",
    )
    assert response.status_code == 201
    tenant = Tenant.objects.get(id=response.data["id"])
    assert tenant.memberships.get(user=user).role == Membership.Role.OWNER
    assert AuditEvent.objects.filter(
        tenant=tenant, actor=user, action="tenant.created"
    ).exists()


@pytest.mark.django_db
def test_foreign_tenant_header_is_rejected():
    user = User.objects.create_user(
        email="user@example.com", password="strong-password-123"
    )
    foreign = Tenant.objects.create(legal_name="Alheia")
    client = APIClient()
    client.force_login(user)
    response = client.get("/api/health/", HTTP_X_TENANT_ID=str(foreign.id))
    assert response.status_code == 403


@pytest.mark.django_db
@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
def test_registration_creates_account_and_starts_session():
    client = APIClient()
    response = client.post(
        "/api/auth/register/",
        {"email": "New@Example.com", "password": "Strong-Pass-2026!xyz"},
        format="json",
    )
    assert response.status_code == 202
    user = User.objects.get(email="new@example.com")
    assert not user.email_verified
    assert not client.session.get("_auth_user_id")
    assert len(mail.outbox) == 1
    duplicate = client.post(
        "/api/auth/register/",
        {"email": "new@example.com", "password": "Strong-Pass-2026!xyz"},
        format="json",
    )
    assert duplicate.status_code == response.status_code
    assert duplicate.content == response.content
    token = default_token_generator.make_token(user)
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    verified = client.get(f"/api/auth/verify-email/?uid={uid}&token={token}")
    assert verified.status_code == 302
    user.refresh_from_db()
    assert user.email_verified
    login_response = client.post(
        "/api/auth/login/",
        {"email": user.email, "password": "Strong-Pass-2026!xyz"},
        format="json",
    )
    assert login_response.status_code == 200
    assert client.session.get("_auth_user_id") == str(user.pk)


@pytest.mark.django_db
@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
def test_password_reset_token_changes_password_and_expires_after_use():
    user = User.objects.create_user(
        email="reset@example.com",
        password="Original-Strong-2026!xyz",
        email_verified=True,
    )
    client = APIClient()
    request = client.post(
        "/api/auth/password-reset/", {"email": user.email}, format="json"
    )
    assert request.status_code == 200
    assert len(mail.outbox) == 1
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    response = client.post(
        "/api/auth/password-reset/confirm/",
        {"uid": uid, "token": token, "password": "New-Strong-Password-2026!"},
        format="json",
    )
    assert response.status_code == 200
    user.refresh_from_db()
    assert user.check_password("New-Strong-Password-2026!")
    repeated = client.post(
        "/api/auth/password-reset/confirm/",
        {"uid": uid, "token": token, "password": "Another-Strong-2026!pass"},
        format="json",
    )
    assert repeated.status_code == 400


@pytest.mark.django_db
def test_registration_rejects_short_password():
    client = APIClient()
    response = client.post(
        "/api/auth/register/",
        {"email": "short@example.com", "password": "weak"},
        format="json",
    )
    assert response.status_code == 400
    assert not User.objects.filter(email="short@example.com").exists()


@pytest.mark.django_db
def test_unverified_account_cannot_sign_in_and_malformed_json_shapes_are_rejected():
    user = User.objects.create_user(
        email="unverified@example.com", password="Strong-Pass-2026!xyz"
    )
    client = APIClient()

    login_response = client.post(
        "/api/auth/login/",
        {"email": user.email, "password": "Strong-Pass-2026!xyz"},
        format="json",
    )
    register_response = client.post(
        "/api/auth/register/", ["not", "an", "object"], format="json"
    )
    reset_response = client.post(
        "/api/auth/password-reset/", ["not", "an", "object"], format="json"
    )

    assert login_response.status_code == 403
    assert register_response.status_code == 400
    assert reset_response.status_code == 400


@pytest.mark.django_db
def test_login_locks_after_five_bad_passwords_and_valid_login_clears_lock():
    user = User.objects.create_user(
        email="locked@example.com", password="Strong-Pass-2026!xyz", email_verified=True
    )
    client = APIClient()
    payload = {"email": user.email, "password": "wrong-password"}

    responses = [
        client.post("/api/auth/login/", payload, format="json") for _ in range(5)
    ]
    blocked = client.post("/api/auth/login/", payload, format="json")
    user.refresh_from_db()
    assert [response.status_code for response in responses] == [400, 400, 400, 400, 429]
    assert blocked.status_code == 429
    assert user.login_locked_until is not None

    user.login_locked_until = None
    user.save(update_fields=["login_locked_until"])
    success = client.post(
        "/api/auth/login/",
        {"email": user.email, "password": "Strong-Pass-2026!xyz"},
        format="json",
    )
    user.refresh_from_db()
    assert success.status_code == 200
    assert user.failed_login_attempts == 0
    assert user.login_locked_until is None


@pytest.mark.django_db
def test_health_reports_database_connection():
    response = APIClient().get("/api/health/")
    assert response.status_code == 200
    assert response.data == {
        "status": "ok",
        "service": "gestao-sx-api",
        "database": "connected",
    }


@pytest.mark.django_db
def test_login_requires_csrf_token():
    User.objects.create_user(
        email="csrf@example.com", password="Strong-Pass-2026!xyz", email_verified=True
    )
    client = APIClient(enforce_csrf_checks=True)
    csrf_response = client.get("/api/csrf/")
    token = csrf_response.json()["csrfToken"]
    payload = {"email": "csrf@example.com", "password": "Strong-Pass-2026!xyz"}

    rejected = client.post("/api/auth/login/", payload, format="json")
    accepted = client.post(
        "/api/auth/login/", payload, format="json", HTTP_X_CSRFTOKEN=token
    )

    assert rejected.status_code == 403
    assert accepted.status_code == 200
