from django.core.exceptions import ValidationError
from django.db import transaction
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError as APIValidationError
from rest_framework.response import Response
from apps.audit.models import AuditEvent
from apps.core.permissions import CanWriteTenant
from .models import Sale
from .serializers import SaleCreateSerializer, SaleSerializer
from .services import cancel_sale, confirm_sale


class SaleViewSet(viewsets.GenericViewSet):
    serializer_class = SaleSerializer

    def get_queryset(self):
        tenant = getattr(self.request, "tenant", None)
        return (
            Sale.objects.filter(tenant=tenant)
            .select_related("customer")
            .prefetch_related("items__product")
            if tenant
            else Sale.objects.none()
        )

    def get_permissions(self):
        return (
            [permissions.IsAuthenticated()]
            if self.action in {"list", "retrieve"}
            else [permissions.IsAuthenticated(), CanWriteTenant()]
        )

    def list(self, request):
        return Response(self.get_serializer(self.get_queryset(), many=True).data)

    def retrieve(self, request, pk=None):
        return Response(self.get_serializer(self.get_object()).data)

    @transaction.atomic
    def create(self, request):
        data = SaleCreateSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        values = data.validated_data
        try:
            sale = confirm_sale(
                tenant=request.tenant,
                actor=request.user,
                customer_id=values["customer"],
                items=values["items"],
                notes=values.get("notes", ""),
            )
        except ValidationError as error:
            raise APIValidationError(error.messages) from error
        AuditEvent.objects.create(
            tenant=request.tenant,
            actor=request.user,
            action="sale.confirmed",
            object_type="Sale",
            object_id=str(sale.pk),
        )
        return Response(self.get_serializer(sale).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def cancel(self, request, pk=None):
        try:
            sale = cancel_sale(
                tenant=request.tenant, actor=request.user, sale=self.get_object()
            )
        except ValidationError as error:
            raise APIValidationError(error.messages) from error
        AuditEvent.objects.create(
            tenant=request.tenant,
            actor=request.user,
            action="sale.cancelled",
            object_type="Sale",
            object_id=str(sale.pk),
        )
        return Response(self.get_serializer(sale).data)
