from django.db import transaction
from rest_framework import permissions, viewsets

from apps.audit.models import AuditEvent
from apps.core.permissions import CanWriteTenant
from .models import Customer
from .serializers import CustomerSerializer


class CustomerViewSet(viewsets.ModelViewSet):
    serializer_class = CustomerSerializer
    http_method_names = ["get", "post", "patch", "head", "options"]

    def get_queryset(self):
        if not self.request.user.is_authenticated or not getattr(self.request, "tenant", None):
            return Customer.objects.none()
        return Customer.objects.filter(tenant=self.request.tenant)

    def get_permissions(self):
        if self.action in {"list", "retrieve"}:
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated(), CanWriteTenant()]

    @transaction.atomic
    def perform_create(self, serializer):
        customer = serializer.save(tenant=self.request.tenant)
        AuditEvent.objects.create(tenant=self.request.tenant, actor=self.request.user, action="customer.created", object_type="Customer", object_id=str(customer.pk))

    @transaction.atomic
    def perform_update(self, serializer):
        customer = serializer.save()
        AuditEvent.objects.create(tenant=self.request.tenant, actor=self.request.user, action="customer.updated", object_type="Customer", object_id=str(customer.pk))
