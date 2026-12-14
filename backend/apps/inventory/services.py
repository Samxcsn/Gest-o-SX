from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction

from apps.catalog.models import Product
from .models import InventoryBalance, InventoryMovement


@transaction.atomic
def record_movement(
    *,
    tenant,
    product_id,
    actor,
    direction,
    quantity,
    reason="",
    reference_type="",
    reference_id="",
):
    quantity = Decimal(quantity)
    if quantity <= 0:
        raise ValidationError("A quantidade deve ser maior que zero.")
    product = (
        Product.objects.select_for_update()
        .filter(id=product_id, tenant=tenant, is_active=True)
        .first()
    )
    if product is None:
        raise ValidationError("Produto não encontrado nesta empresa.")
    if not product.tracks_stock:
        raise ValidationError("Este produto não controla estoque.")
    balance, _ = InventoryBalance.objects.get_or_create(tenant=tenant, product=product)
    balance = InventoryBalance.objects.select_for_update().get(pk=balance.pk)
    if direction in {"in", "sale_reversal"}:
        delta = quantity
        movement_type = (
            InventoryMovement.Type.RECEIPT
            if direction == "in"
            else InventoryMovement.Type.SALE_REVERSAL
        )
    elif direction in {"out", "sale"}:
        delta = -quantity
        movement_type = (
            InventoryMovement.Type.ISSUE
            if direction == "out"
            else InventoryMovement.Type.SALE
        )
    else:
        raise ValidationError("Tipo de movimentação inválido.")
    if balance.on_hand + delta < 0:
        raise ValidationError("Estoque insuficiente para esta saída.")
    balance.on_hand += delta
    balance.save(update_fields=["on_hand", "updated_at"])
    movement = InventoryMovement.objects.create(
        tenant=tenant,
        product=product,
        movement_type=movement_type,
        quantity_delta=delta,
        reason=reason,
        reference_type=reference_type,
        reference_id=reference_id,
        actor=actor,
    )
    return movement
