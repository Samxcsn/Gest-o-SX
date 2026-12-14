from decimal import Decimal
from unittest.mock import patch

import pytest
from rest_framework.test import APIClient

from apps.catalog.models import Product
from apps.customers.models import Customer
from apps.finance.models import Receivable
from apps.inventory.models import InventoryBalance, InventoryMovement
from apps.tenants.models import Membership, Tenant
from apps.users.models import User


@pytest.mark.django_db
def test_sale_uses_server_price_and_updates_stock_and_receivable():
    user = User.objects.create_user(
        email="seller@example.com", password="strong-password-123"
    )
    tenant = Tenant.objects.create(legal_name="Loja Exemplo")
    Membership.objects.create(user=user, tenant=tenant, role="owner")
    customer = Customer.objects.create(tenant=tenant, name="Cliente Exemplo")
    product = Product.objects.create(
        tenant=tenant, name="Café", sale_price=Decimal("12.50")
    )
    InventoryBalance.objects.filter(tenant=tenant, product=product).update(
        on_hand=Decimal("5")
    )
    client = APIClient()
    client.force_login(user)

    response = client.post(
        "/api/sales/",
        {
            "customer": str(customer.pk),
            "items": [
                {"product": str(product.pk), "quantity": "2", "unit_price": "0.01"}
            ],
        },
        format="json",
        HTTP_X_TENANT_ID=str(tenant.pk),
    )

    assert response.status_code == 201, response.data
    assert response.data["total"] == "25.00"
    assert response.data["items"][0]["unit_price"] == "12.50"
    assert InventoryBalance.objects.get(
        tenant=tenant, product=product
    ).on_hand == Decimal("3.000")
    assert Receivable.objects.get(sale_id=response.data["id"]).amount == Decimal(
        "25.00"
    )
    assert InventoryMovement.objects.filter(
        reference_id=response.data["id"], movement_type="sale"
    ).exists()


@pytest.mark.django_db
def test_sale_rejects_insufficient_stock_without_partial_records():
    user = User.objects.create_user(
        email="seller2@example.com", password="strong-password-123"
    )
    tenant = Tenant.objects.create(legal_name="Loja Dois")
    Membership.objects.create(user=user, tenant=tenant, role="owner")
    customer = Customer.objects.create(tenant=tenant, name="Cliente")
    product = Product.objects.create(
        tenant=tenant, name="Produto", sale_price=Decimal("10.00")
    )
    client = APIClient()
    client.force_login(user)

    response = client.post(
        "/api/sales/",
        {
            "customer": str(customer.pk),
            "items": [{"product": str(product.pk), "quantity": "1"}],
        },
        format="json",
        HTTP_X_TENANT_ID=str(tenant.pk),
    )

    assert response.status_code == 400
    assert not tenant.sales.exists()
    assert InventoryBalance.objects.get(tenant=tenant, product=product).on_hand == 0


@pytest.mark.django_db
def test_sale_and_customer_queries_are_tenant_scoped():
    user = User.objects.create_user(
        email="seller3@example.com", password="strong-password-123"
    )
    own = Tenant.objects.create(legal_name="Minha Loja")
    foreign = Tenant.objects.create(legal_name="Outra Loja")
    Membership.objects.create(user=user, tenant=own, role="owner")
    Customer.objects.create(tenant=foreign, name="Cliente Alheio")
    client = APIClient()
    client.force_login(user)

    response = client.get("/api/customers/", HTTP_X_TENANT_ID=str(own.pk))

    assert response.status_code == 200
    assert response.data == []


@pytest.mark.django_db
def test_cancelling_unpaid_sale_restores_stock_and_keeps_movement_history():
    user = User.objects.create_user(
        email="cancel@example.com", password="strong-password-123"
    )
    tenant = Tenant.objects.create(legal_name="Loja Cancelamento")
    Membership.objects.create(user=user, tenant=tenant, role="owner")
    customer = Customer.objects.create(tenant=tenant, name="Cliente")
    product = Product.objects.create(
        tenant=tenant, name="Produto", sale_price=Decimal("9.90")
    )
    balance = InventoryBalance.objects.get(tenant=tenant, product=product)
    balance.on_hand = Decimal("4")
    balance.save(update_fields=["on_hand"])
    client = APIClient()
    client.force_login(user)
    sale_response = client.post(
        "/api/sales/",
        {
            "customer": str(customer.pk),
            "items": [{"product": str(product.pk), "quantity": "2"}],
        },
        format="json",
        HTTP_X_TENANT_ID=str(tenant.pk),
    )
    sale_id = sale_response.data["id"]

    response = client.post(
        f"/api/sales/{sale_id}/cancel/",
        {},
        format="json",
        HTTP_X_TENANT_ID=str(tenant.pk),
    )

    assert response.status_code == 200
    assert response.data["status"] == "cancelled"
    assert InventoryBalance.objects.get(pk=balance.pk).on_hand == Decimal("4.000")
    assert InventoryMovement.objects.filter(reference_id=sale_id).count() == 2


@pytest.mark.django_db
def test_sale_and_audit_write_rollback_together():
    user = User.objects.create_user(
        email="audit@example.com", password="strong-password-123"
    )
    tenant = Tenant.objects.create(legal_name="Loja Auditoria")
    Membership.objects.create(user=user, tenant=tenant, role="owner")
    customer = Customer.objects.create(tenant=tenant, name="Cliente")
    product = Product.objects.create(
        tenant=tenant, name="Produto", sale_price=Decimal("10.00")
    )
    InventoryBalance.objects.filter(tenant=tenant, product=product).update(
        on_hand=Decimal("3")
    )
    client = APIClient()
    client.force_login(user)
    client.raise_request_exception = False

    with patch("apps.sales.views.AuditEvent.objects.create", side_effect=RuntimeError):
        response = client.post(
            "/api/sales/",
            {
                "customer": str(customer.pk),
                "items": [{"product": str(product.pk), "quantity": "1"}],
            },
            format="json",
            HTTP_X_TENANT_ID=str(tenant.pk),
        )

    assert response.status_code == 500
    assert not tenant.sales.exists()
    assert InventoryBalance.objects.get(
        tenant=tenant, product=product
    ).on_hand == Decimal("3.000")
