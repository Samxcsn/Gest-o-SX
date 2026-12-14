import uuid

from django.core.validators import EmailValidator
from django.db import models


class Customer(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey("tenants.Tenant", on_delete=models.CASCADE, related_name="customers")
    name = models.CharField(max_length=180)
    document = models.CharField(max_length=14, blank=True)
    email = models.EmailField(blank=True, validators=[EmailValidator()])
    phone = models.CharField(max_length=24, blank=True)
    whatsapp = models.CharField(max_length=24, blank=True)
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        constraints = [models.UniqueConstraint(fields=["tenant", "document"], condition=~models.Q(document=""), name="unique_customer_document_per_tenant")]
        indexes = [models.Index(fields=["tenant", "name"]), models.Index(fields=["tenant", "email"])]

    def __str__(self):
        return self.name
