import pytest
from rest_framework.test import APIClient

from apps.audit.models import AuditEvent
from apps.tenants.models import Membership, Tenant
from apps.users.models import User


@pytest.mark.django_db
def test_tenant_list_only_returns_memberships():
    user = User.objects.create_user(email="one@example.com", password="strong-password-123")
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
    user = User.objects.create_user(email="owner@example.com", password="strong-password-123")
    client = APIClient()
    client.force_authenticate(user)
    response = client.post("/api/tenants/", {"legal_name": "Nova Empresa", "segment": "varejo"}, format="json")
    assert response.status_code == 201
    tenant = Tenant.objects.get(id=response.data["id"])
    assert tenant.memberships.get(user=user).role == Membership.Role.OWNER
    assert AuditEvent.objects.filter(tenant=tenant, actor=user, action="tenant.created").exists()


@pytest.mark.django_db
def test_foreign_tenant_header_is_rejected():
    user = User.objects.create_user(email="user@example.com", password="strong-password-123")
    foreign = Tenant.objects.create(legal_name="Alheia")
    client = APIClient()
    client.force_login(user)
    response = client.get("/api/health/", HTTP_X_TENANT_ID=str(foreign.id))
    assert response.status_code == 403


@pytest.mark.django_db
def test_registration_creates_account_and_starts_session():
    client = APIClient()
    response = client.post("/api/auth/register/", {"email": "New@Example.com", "password": "Strong-Pass-2026!xyz"}, format="json")
    assert response.status_code == 201
    user = User.objects.get(email="new@example.com")
    assert client.session.get("_auth_user_id") == str(user.pk)


@pytest.mark.django_db
def test_registration_rejects_short_password():
    client = APIClient()
    response = client.post("/api/auth/register/", {"email": "short@example.com", "password": "weak"}, format="json")
    assert response.status_code == 400
    assert not User.objects.filter(email="short@example.com").exists()


@pytest.mark.django_db
def test_health_reports_database_connection():
    response = APIClient().get("/api/health/")
    assert response.status_code == 200
    assert response.data == {"status": "ok", "service": "gestao-sx-api", "database": "connected"}
