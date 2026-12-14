from decimal import Decimal
from rest_framework import serializers
from .models import InventoryBalance, InventoryMovement


class InventoryBalanceSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    sku = serializers.CharField(source="product.sku", read_only=True)

    class Meta:
        model = InventoryBalance
        fields = ["id", "product", "product_name", "sku", "on_hand", "updated_at"]


class InventoryMovementSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = InventoryMovement
        fields = [
            "id",
            "product",
            "product_name",
            "movement_type",
            "quantity_delta",
            "reason",
            "reference_type",
            "reference_id",
            "created_at",
        ]
        read_only_fields = fields


class MovementRequestSerializer(serializers.Serializer):
    product = serializers.UUIDField()
    direction = serializers.ChoiceField(choices=["in", "out"])
    quantity = serializers.DecimalField(
        max_digits=12, decimal_places=3, min_value=Decimal("0.001")
    )
    reason = serializers.CharField(max_length=240, required=False, allow_blank=True)
