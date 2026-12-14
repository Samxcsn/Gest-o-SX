import uuid

from django.core.validators import MinValueValidator
from django.db import models


class InventoryBalance(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        "tenants.Tenant", on_delete=models.CASCADE, related_name="inventory_balances"
    )
    product = models.ForeignKey(
        "catalog.Product", on_delete=models.PROTECT, related_name="inventory_balances"
    )
    on_hand = models.DecimalField(
        max_digits=12, decimal_places=3, default=0, validators=[MinValueValidator(0)]
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "product"],
                name="unique_inventory_balance_per_product",
            ),
            models.CheckConstraint(
                condition=models.Q(on_hand__gte=0), name="inventory_balance_nonnegative"
            ),
        ]
        indexes = [models.Index(fields=["tenant", "on_hand"])]


class InventoryMovement(models.Model):
    class Type(models.TextChoices):
        RECEIPT = "receipt", "Entrada"
        ISSUE = "issue", "Saída"
        SALE = "sale", "Venda"
        SALE_REVERSAL = "sale_reversal", "Estorno de venda"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        "tenants.Tenant", on_delete=models.PROTECT, related_name="inventory_movements"
    )
    product = models.ForeignKey(
        "catalog.Product", on_delete=models.PROTECT, related_name="inventory_movements"
    )
    movement_type = models.CharField(max_length=20, choices=Type.choices)
    quantity_delta = models.DecimalField(max_digits=12, decimal_places=3)
    reason = models.CharField(max_length=240, blank=True)
    reference_type = models.CharField(max_length=48, blank=True)
    reference_id = models.CharField(max_length=64, blank=True)
    actor = models.ForeignKey("users.User", null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["tenant", "product", "created_at"])]

    def save(self, *args, **kwargs):
        if self.pk and InventoryMovement.objects.filter(pk=self.pk).exists():
            raise ValueError(
                "Movimentações de estoque confirmadas não podem ser alteradas."
            )
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError(
            "Movimentações de estoque não podem ser excluídas; registre o movimento inverso."
        )
