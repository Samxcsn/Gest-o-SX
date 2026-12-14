from django.core.exceptions import ValidationError
from django.db import transaction
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError as APIValidationError
from rest_framework.response import Response
from apps.audit.models import AuditEvent
from apps.core.permissions import CanManageFinance
from .models import Payment, Receivable
from .serializers import PaymentRequestSerializer, ReceivableSerializer


class ReceivableViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ReceivableSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        tenant = getattr(self.request, "tenant", None)
        return (
            Receivable.objects.filter(tenant=tenant).select_related("customer")
            if tenant
            else Receivable.objects.none()
        )

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[permissions.IsAuthenticated, CanManageFinance],
    )
    def payments(self, request, pk=None):
        receivable = self.get_object()
        data = PaymentRequestSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        try:
            with transaction.atomic():
                receivable = Receivable.objects.select_for_update().get(
                    pk=receivable.pk, tenant=request.tenant
                )
                amount = data.validated_data["amount"]
                if (
                    receivable.status == Receivable.Status.CANCELLED
                    or amount > receivable.amount - receivable.paid_amount
                ):
                    raise ValidationError(
                        "Valor excede o saldo ou o recebível foi cancelado."
                    )
                payment = Payment.objects.create(
                    tenant=request.tenant,
                    receivable=receivable,
                    actor=request.user,
                    **data.validated_data,
                )
                receivable.paid_amount += amount
                receivable.status = (
                    Receivable.Status.PAID
                    if receivable.paid_amount == receivable.amount
                    else Receivable.Status.PARTIAL
                )
                receivable.save(update_fields=["paid_amount", "status"])
                AuditEvent.objects.create(
                    tenant=request.tenant,
                    actor=request.user,
                    action="finance.payment.created",
                    object_type="Payment",
                    object_id=str(payment.pk),
                )
        except ValidationError as error:
            raise APIValidationError(error.messages) from error
        return Response(
            self.get_serializer(receivable).data, status=status.HTTP_201_CREATED
        )
