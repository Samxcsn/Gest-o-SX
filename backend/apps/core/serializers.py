from rest_framework import serializers
from apps.tenants.models import Membership, Tenant
from django.db import transaction


class TenantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tenant
        fields = [
            "id",
            "legal_name",
            "trade_name",
            "tax_id",
            "segment",
            "timezone",
            "settings",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    @transaction.atomic
    def create(self, validated_data):
        tenant = Tenant.objects.create(**validated_data)
        Membership.objects.create(
            tenant=tenant, user=self.context["request"].user, role=Membership.Role.OWNER
        )
        return tenant
