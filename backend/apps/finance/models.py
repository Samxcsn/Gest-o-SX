import uuid
from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import models


class Receivable(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "Em aberto"
        PARTIAL = "partial", "Parcial"
        PAID = "paid", "Pago"
        CANCELLED = "cancelled", "Cancelado"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        "tenants.Tenant", on_delete=models.PROTECT, related_name="receivables"
    )
    sale = models.OneToOneField(
        "sales.Sale", on_delete=models.PROTECT, related_name="receivable"
    )
    customer = models.ForeignKey(
        "customers.Customer", on_delete=models.PROTECT, related_name="receivables"
    )
    amount = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    due_date = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.OPEN
    )
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def balance(self):
        return self.amount - self.paid_amount


class Payment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey("tenants.Tenant", on_delete=models.PROTECT)
    receivable = models.ForeignKey(
        Receivable, on_delete=models.PROTECT, related_name="payments"
    )
    amount = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    method = models.CharField(max_length=24)
    reference = models.CharField(max_length=120, blank=True)
    actor = models.ForeignKey("users.User", null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if self.pk and Payment.objects.filter(pk=self.pk).exists():
            raise ValueError("Pagamentos confirmados são imutáveis.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError(
            "Pagamentos não podem ser excluídos; faça um estorno auditado."
        )
