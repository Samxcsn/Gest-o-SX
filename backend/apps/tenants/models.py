import uuid
from django.conf import settings
from django.db import models

class Tenant(models.Model):
    SEGMENTS = [(v, v.replace("_", " ").title()) for v in ("varejo", "atacado", "oficina", "servicos", "beleza", "industria", "outro")]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    legal_name = models.CharField("razão social", max_length=180)
    trade_name = models.CharField("nome fantasia", max_length=180, blank=True)
    tax_id = models.CharField("CPF/CNPJ", max_length=14, blank=True)
    segment = models.CharField(max_length=24, choices=SEGMENTS, default="outro")
    timezone = models.CharField(max_length=64, default="America/Sao_Paulo")
    settings = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ["legal_name"]
        constraints = [models.UniqueConstraint(fields=["tax_id"], condition=~models.Q(tax_id=""), name="tenant_unique_nonempty_tax_id")]
    def __str__(self):
        return self.trade_name or self.legal_name

class Membership(models.Model):
    class Role(models.TextChoices):
        OWNER = "owner", "Proprietário"
        ADMIN = "admin", "Administrador"
        MANAGER = "manager", "Gerente"
        FINANCE = "finance", "Financeiro"
        STAFF = "staff", "Funcionário"
        READ_ONLY = "read_only", "Somente leitura"
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="memberships")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="memberships")
    role = models.CharField(max_length=16, choices=Role.choices, default=Role.STAFF)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=["tenant", "user"], name="unique_tenant_membership")]
