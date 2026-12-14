from django.core.exceptions import ValidationError
from django.db import models, transaction
from rest_framework import permissions, status, viewsets
from rest_framework.exceptions import ValidationError as APIValidationError
from rest_framework.response import Response

from apps.audit.models import AuditEvent
from apps.core.permissions import CanWriteTenant
from .models import InventoryBalance, InventoryMovement
from .serializers import (
    InventoryBalanceSerializer,
    InventoryMovementSerializer,
    MovementRequestSerializer,
)
from .services import record_movement


class InventoryBalanceViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = InventoryBalanceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if not getattr(self.request, "tenant", None):
            return InventoryBalance.objects.none()
        queryset = InventoryBalance.objects.filter(
            tenant=self.request.tenant, product__tracks_stock=True
        ).select_related("product")
        low = self.request.query_params.get("low")
        if low == "true":
            queryset = queryset.filter(on_hand__lte=models.F("product__minimum_stock"))
        return queryset


class InventoryMovementViewSet(viewsets.GenericViewSet):
    serializer_class = InventoryMovementSerializer
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        if not getattr(self.request, "tenant", None):
            return InventoryMovement.objects.none()
        queryset = InventoryMovement.objects.filter(
            tenant=self.request.tenant
        ).select_related("product", "actor")
        product = self.request.query_params.get("product")
        return queryset.filter(product_id=product) if product else queryset

    def get_permissions(self):
        if self.action == "list":
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated(), CanWriteTenant()]

    def list(self, request):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        data = self.get_serializer(page or queryset, many=True).data
        return self.get_paginated_response(data) if page is not None else Response(data)

    @transaction.atomic
    def create(self, request):
        serializer = MovementRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        values = serializer.validated_data
        try:
            movement = record_movement(
                tenant=request.tenant,
                product_id=values["product"],
                actor=request.user,
                direction=values["direction"],
                quantity=values["quantity"],
                reason=values.get("reason", ""),
            )
        except ValidationError as error:
            raise APIValidationError(error.messages) from error
        AuditEvent.objects.create(
            tenant=request.tenant,
            actor=request.user,
            action="inventory.movement.created",
            object_type="InventoryMovement",
            object_id=str(movement.pk),
        )
        return Response(
            InventoryMovementSerializer(movement).data, status=status.HTTP_201_CREATED
        )
