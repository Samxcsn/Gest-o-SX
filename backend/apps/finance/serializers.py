from decimal import Decimal

from rest_framework import serializers
from .models import Receivable


class ReceivableSerializer(serializers.ModelSerializer):
    balance = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    customer_name = serializers.CharField(source="customer.name", read_only=True)

    class Meta:
        model = Receivable
        fields = [
            "id",
            "sale",
            "customer",
            "customer_name",
            "amount",
            "paid_amount",
            "balance",
            "due_date",
            "status",
            "created_at",
        ]
        read_only_fields = fields


class PaymentRequestSerializer(serializers.Serializer):
    amount = serializers.DecimalField(
        max_digits=12, decimal_places=2, min_value=Decimal("0.01")
    )
    method = serializers.ChoiceField(
        choices=["pix", "cash", "credit_card", "debit_card", "bank_transfer", "other"]
    )
    reference = serializers.CharField(max_length=120, required=False, allow_blank=True)
