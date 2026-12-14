from decimal import Decimal

import pytest
from rest_framework.test import APIClient

from apps.catalog.models import Product
from apps.customers.models import Customer
from apps.finance.models import Payment, Receivable
from apps.sales.models import Sale
from apps.tenants.models import Membership, Tenant
from apps.users.models import User


@pytest.mark.django_db
def test_partial_receipts_are_scoped_authorized_and_cannot_overpay():
    user = User.objects.create_user(
        email="finance@example.com", password="strong-password-123"
    )
    tenant = Tenant.objects.create(legal_name="Empresa Financeira")
    Membership.objects.create(user=user, tenant=tenant, role="finance")
    customer = Customer.objects.create(tenant=tenant, name="Cliente")
    Product.objects.create(
        tenant=tenant, name="Serviço", sale_price=Decimal("20.00"), tracks_stock=False
    )
    sale = Sale.objects.create(tenant=tenant, customer=customer, total=Decimal("20.00"))
    receivable = Receivable.objects.create(
        tenant=tenant, sale=sale, customer=customer, amount=Decimal("20.00")
    )
    client = APIClient()
    client.force_login(user)

    partial = client.post(
        f"/api/finance/receivables/{receivable.pk}/payments/",
        {"amount": "7.50", "method": "pix"},
        format="json",
        HTTP_X_TENANT_ID=str(tenant.pk),
    )
    overpayment = client.post(
        f"/api/finance/receivables/{receivable.pk}/payments/",
        {"amount": "12.51", "method": "pix"},
        format="json",
        HTTP_X_TENANT_ID=str(tenant.pk),
    )

    assert partial.status_code == 201
    assert partial.data["status"] == "partial"
    assert partial.data["balance"] == "12.50"
    assert overpayment.status_code == 400
    receivable.refresh_from_db()
    assert receivable.paid_amount == Decimal("7.50")
    assert Payment.objects.filter(receivable=receivable).count() == 1


@pytest.mark.django_db
def test_read_only_membership_cannot_register_financial_payment():
    user = User.objects.create_user(
        email="readonly@example.com", password="strong-password-123"
    )
    tenant = Tenant.objects.create(legal_name="Empresa Leitura")
    Membership.objects.create(user=user, tenant=tenant, role="read_only")
    customer = Customer.objects.create(tenant=tenant, name="Cliente")
    sale = Sale.objects.create(tenant=tenant, customer=customer, total=Decimal("5.00"))
    receivable = Receivable.objects.create(
        tenant=tenant, sale=sale, customer=customer, amount=Decimal("5.00")
    )
    client = APIClient()
    client.force_login(user)

    response = client.post(
        f"/api/finance/receivables/{receivable.pk}/payments/",
        {"amount": "5.00", "method": "cash"},
        format="json",
        HTTP_X_TENANT_ID=str(tenant.pk),
    )

    assert response.status_code == 403
    assert not Payment.objects.filter(receivable=receivable).exists()
