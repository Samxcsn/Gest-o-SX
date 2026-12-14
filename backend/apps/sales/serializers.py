from decimal import Decimal

from rest_framework import serializers
from .models import Sale, SaleItem


class SaleItemRequestSerializer(serializers.Serializer):
    product = serializers.UUIDField()
    quantity = serializers.DecimalField(
        max_digits=12, decimal_places=3, min_value=Decimal("0.001")
    )


class SaleCreateSerializer(serializers.Serializer):
    customer = serializers.UUIDField()
    items = SaleItemRequestSerializer(many=True, allow_empty=False)
    notes = serializers.CharField(max_length=500, required=False, allow_blank=True)


class SaleItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = SaleItem
        fields = ["id", "product", "product_name", "quantity", "unit_price", "subtotal"]


class SaleSerializer(serializers.ModelSerializer):
    items = SaleItemSerializer(many=True, read_only=True)
    customer_name = serializers.CharField(source="customer.name", read_only=True)

    class Meta:
        model = Sale
        fields = [
            "id",
            "customer",
            "customer_name",
            "items",
            "total",
            "status",
            "notes",
            "created_at",
            "cancelled_at",
        ]
