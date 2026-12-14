from django.db import transaction
from rest_framework import permissions, viewsets

from apps.audit.models import AuditEvent
from apps.core.permissions import CanWriteTenant
from .models import Product
from .serializers import ProductSerializer

class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    http_method_names = ["get", "post", "patch", "head", "options"]

    def get_queryset(self):
        if not self.request.user.is_authenticated or not getattr(self.request, "tenant", None):
            return Product.objects.none()
        queryset = Product.objects.filter(tenant=self.request.tenant)
        category = self.request.query_params.get("category")
        search = self.request.query_params.get("search")
        if category:
            queryset = queryset.filter(category__iexact=category)
        if search:
            queryset = queryset.filter(name__icontains=search) | queryset.filter(sku__icontains=search)
        return queryset.distinct()

    def get_permissions(self):
        if self.action in {"list", "retrieve"}:
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated(), CanWriteTenant()]

    @transaction.atomic
    def perform_create(self, serializer):
        product = serializer.save(tenant=self.request.tenant)
        AuditEvent.objects.create(tenant=self.request.tenant, actor=self.request.user, action="product.created", object_type="Product", object_id=str(product.pk))

    @transaction.atomic
    def perform_update(self, serializer):
        product = serializer.save()
        AuditEvent.objects.create(tenant=self.request.tenant, actor=self.request.user, action="product.updated", object_type="Product", object_id=str(product.pk))
