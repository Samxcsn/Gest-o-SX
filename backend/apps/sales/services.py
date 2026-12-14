from decimal import Decimal, ROUND_HALF_UP
from django.core.exceptions import ValidationError
from django.db import transaction
from apps.customers.models import Customer
from apps.catalog.models import Product
from apps.inventory.services import record_movement
from apps.finance.models import Receivable
from .models import Sale, SaleItem

CENT = Decimal("0.01")


@transaction.atomic
def confirm_sale(*, tenant, actor, customer_id, items, notes=""):
    customer = Customer.objects.filter(
        pk=customer_id, tenant=tenant, is_active=True
    ).first()
    if not customer:
        raise ValidationError("Cliente não encontrado nesta empresa.")
    sale = Sale.objects.create(
        tenant=tenant, customer=customer, created_by=actor, notes=notes
    )
    total = Decimal("0.00")
    for requested in items:
        product = (
            Product.objects.select_for_update()
            .filter(pk=requested["product"], tenant=tenant, is_active=True)
            .first()
        )
        if not product:
            raise ValidationError("Produto não encontrado nesta empresa.")
        quantity = requested["quantity"]
        subtotal = (product.sale_price * quantity).quantize(
            CENT, rounding=ROUND_HALF_UP
        )
        SaleItem.objects.create(
            sale=sale,
            product=product,
            quantity=quantity,
            unit_price=product.sale_price,
            subtotal=subtotal,
        )
        if product.tracks_stock:
            record_movement(
                tenant=tenant,
                product_id=product.pk,
                actor=actor,
                direction="sale",
                quantity=quantity,
                reason=f"Venda {sale.pk}",
                reference_type="Sale",
                reference_id=str(sale.pk),
            )
        total += subtotal
    sale.total = total.quantize(CENT, rounding=ROUND_HALF_UP)
    sale.save(update_fields=["total"])
    Receivable.objects.create(
        tenant=tenant, sale=sale, customer=customer, amount=sale.total
    )
    return sale


@transaction.atomic
def cancel_sale(*, tenant, actor, sale):
    sale = Sale.objects.select_for_update().filter(pk=sale.pk, tenant=tenant).first()
    if not sale or sale.status != Sale.Status.CONFIRMED:
        raise ValidationError("Venda não encontrada ou já cancelada.")
    receivable = Receivable.objects.select_for_update().get(sale=sale, tenant=tenant)
    if receivable.paid_amount:
        raise ValidationError(
            "Não é possível cancelar venda com pagamentos registrados; processe o estorno financeiro primeiro."
        )
    for item in sale.items.select_related("product"):
        if item.product.tracks_stock:
            record_movement(
                tenant=tenant,
                product_id=item.product_id,
                actor=actor,
                direction="sale_reversal",
                quantity=item.quantity,
                reason=f"Cancelamento {sale.pk}",
                reference_type="Sale",
                reference_id=str(sale.pk),
            )
    from django.utils import timezone

    sale.status = Sale.Status.CANCELLED
    sale.cancelled_at = timezone.now()
    sale.save(update_fields=["status", "cancelled_at"])
    receivable.status = Receivable.Status.CANCELLED
    receivable.save(update_fields=["status"])
    return sale
