import json
import logging

from django.conf import settings
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.core.validators import validate_email
from django.db import IntegrityError, connection, transaction
from django.http import HttpResponseRedirect, JsonResponse
from django.middleware.csrf import get_token
from django.utils.encoding import force_bytes, force_str
from django.utils import timezone
from datetime import timedelta
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework import permissions, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from apps.audit.models import AuditEvent
from apps.tenants.models import Tenant
from .permissions import CanManageTenant
from .serializers import TenantSerializer

logger = logging.getLogger(__name__)


def _json_object(request):
    try:
        payload = json.loads(request.body)
    except (ValueError, UnicodeDecodeError):
        return None
    return payload if isinstance(payload, dict) else None


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def health(request):
    try:
        connection.ensure_connection()
    except Exception:
        return Response(
            {"status": "unavailable", "service": "gestao-sx-api"}, status=503
        )
    return Response(
        {"status": "ok", "service": "gestao-sx-api", "database": "connected"}
    )


@ensure_csrf_cookie
def csrf(request):
    return JsonResponse({"csrfToken": get_token(request)})


@csrf_protect
def session_login(request):
    if request.method != "POST":
        return JsonResponse({"detail": "Método não permitido."}, status=405)
    payload = _json_object(request)
    if payload is None:
        return JsonResponse({"detail": "Corpo JSON inválido."}, status=400)
    email = payload.get("email", "")
    if not isinstance(email, str):
        email = ""
    password = payload.get("password", "")
    model = get_user_model()
    known_user = model.objects.filter(email=email.strip().lower()).first()
    now = timezone.now()
    if (
        known_user
        and known_user.login_locked_until
        and known_user.login_locked_until > now
    ):
        return JsonResponse(
            {
                "detail": "E-mail ou senha inválidos. Aguarde um pouco e tente novamente."
            },
            status=400,
        )
    user = authenticate(
        request,
        username=email.strip().lower(),
        password=password if isinstance(password, str) else "",
    )
    if user is None:
        if known_user:
            with transaction.atomic():
                locked = model.objects.select_for_update().get(pk=known_user.pk)
                if (
                    not locked.login_failure_window_started
                    or locked.login_failure_window_started < now - timedelta(minutes=15)
                ):
                    locked.failed_login_attempts = 0
                    locked.login_failure_window_started = now
                locked.failed_login_attempts += 1
                if locked.failed_login_attempts >= 5:
                    locked.login_locked_until = now + timedelta(minutes=15)
                locked.save(
                    update_fields=[
                        "failed_login_attempts",
                        "login_failure_window_started",
                        "login_locked_until",
                    ]
                )
                if locked.login_locked_until and locked.login_locked_until > now:
                    return JsonResponse(
                        {
                            "detail": "E-mail ou senha inválidos. Aguarde um pouco e tente novamente."
                        },
                        status=400,
                    )
        return JsonResponse(
            {
                "detail": "E-mail ou senha inválidos. Aguarde um pouco e tente novamente."
            },
            status=400,
        )
    if user.failed_login_attempts or user.login_locked_until:
        model.objects.filter(pk=user.pk).update(
            failed_login_attempts=0,
            login_failure_window_started=None,
            login_locked_until=None,
        )
    if not user.email_verified:
        return JsonResponse(
            {
                "detail": "Confirme seu e-mail antes de entrar. Reenvie o link de confirmação se necessário."
            },
            status=403,
        )
    login(request, user)
    return JsonResponse({"id": str(user.id), "email": user.email})


@csrf_protect
def session_register(request):
    if request.method != "POST":
        return JsonResponse({"detail": "Método não permitido."}, status=405)
    payload = _json_object(request)
    if payload is None:
        return JsonResponse({"detail": "Corpo JSON inválido."}, status=400)
    email_value = payload.get("email", "")
    password = payload.get("password", "")
    if not isinstance(email_value, str) or not isinstance(password, str):
        return JsonResponse(
            {"detail": "Informe um e-mail e uma senha válidos."}, status=400
        )
    email = email_value.strip().lower()
    if not email or len(email) > 254:
        return JsonResponse({"detail": "Informe um e-mail válido."}, status=400)
    try:
        validate_email(email)
    except ValidationError:
        return JsonResponse({"detail": "Informe um e-mail válido."}, status=400)
    try:
        validate_password(password)
    except ValidationError as error:
        return JsonResponse({"detail": list(error.messages)}, status=400)
    try:
        with transaction.atomic():
            user = get_user_model().objects.create_user(email=email, password=password)
    except IntegrityError:
        user = (
            get_user_model()
            .objects.filter(email=email, is_active=True, email_verified=False)
            .first()
        )
    if user and not user.email_verified:
        try:
            _send_account_link(user, "verify")
        except Exception:
            logger.error("Failed to send an email verification message.")
    return JsonResponse(
        {
            "detail": "Se o cadastro puder prosseguir, enviaremos um link de confirmação."
        },
        status=202,
    )


def _send_account_link(user, purpose):
    model = get_user_model()
    now = timezone.now()
    field = (
        "last_verification_email_at"
        if purpose == "verify"
        else "last_password_reset_email_at"
    )
    with transaction.atomic():
        user = model.objects.select_for_update().get(pk=user.pk)
        last_sent = getattr(user, field)
        if last_sent and last_sent > now - timedelta(minutes=2):
            return False
        setattr(user, field, now)
        user.save(update_fields=[field])
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    if purpose == "verify":
        url = f"{settings.FRONTEND_URL}/?verify_uid={uid}&verify_token={token}"
        subject, action = "Confirme seu e-mail — Gestão SX", "confirmar seu e-mail"
    else:
        url = f"{settings.FRONTEND_URL}/?reset_uid={uid}&reset_token={token}"
        subject, action = "Redefina sua senha — Gestão SX", "redefinir sua senha"
    send_mail(
        subject,
        f"Use este link para {action}:\n\n{url}\n\nSe você não solicitou esta mensagem, ignore-a.",
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        fail_silently=False,
    )
    return True


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def session_verify_email(request):
    uid = request.query_params.get("uid", "")
    token = request.query_params.get("token", "")
    try:
        user_id = force_str(urlsafe_base64_decode(uid))
        user = get_user_model().objects.get(pk=user_id, is_active=True)
    except (TypeError, ValueError, OverflowError, get_user_model().DoesNotExist):
        return Response({"detail": "Link inválido ou expirado."}, status=400)
    if not default_token_generator.check_token(user, token):
        return Response({"detail": "Link inválido ou expirado."}, status=400)
    if not user.email_verified:
        user.email_verified = True
        user.save(update_fields=["email_verified"])
    return HttpResponseRedirect(f"{settings.FRONTEND_URL}/?verified=1")


@csrf_protect
def session_resend_verification(request):
    if request.method != "POST":
        return JsonResponse({"detail": "Método não permitido."}, status=405)
    payload = _json_object(request)
    if payload is None:
        return JsonResponse({"detail": "Corpo JSON inválido."}, status=400)
    email = payload.get("email", "")
    if isinstance(email, str):
        user = (
            get_user_model()
            .objects.filter(
                email=email.strip().lower(), is_active=True, email_verified=False
            )
            .first()
        )
        if user:
            try:
                _send_account_link(user, "verify")
            except Exception:
                logger.error("Failed to resend an email verification message.")
    return JsonResponse(
        {"detail": "Se a conta precisar de confirmação, enviaremos um link."}
    )


@csrf_protect
def session_reset_request(request):
    if request.method != "POST":
        return JsonResponse({"detail": "Método não permitido."}, status=405)
    payload = _json_object(request)
    if payload is None:
        return JsonResponse({"detail": "Corpo JSON inválido."}, status=400)
    email = payload.get("email", "")
    if isinstance(email, str):
        user = (
            get_user_model()
            .objects.filter(
                email=email.strip().lower(), is_active=True, email_verified=True
            )
            .first()
        )
        if user:
            try:
                _send_account_link(user, "reset")
            except Exception:
                logger.error("Failed to send a password reset message.")
    return JsonResponse(
        {"detail": "Se houver uma conta elegível, enviaremos as instruções por e-mail."}
    )


@csrf_protect
def session_reset_confirm(request):
    if request.method != "POST":
        return JsonResponse({"detail": "Método não permitido."}, status=405)
    try:
        payload = _json_object(request)
        if payload is None:
            raise ValueError
        user_id = force_str(urlsafe_base64_decode(payload.get("uid", "")))
        user = get_user_model().objects.get(
            pk=user_id, is_active=True, email_verified=True
        )
    except (ValueError, TypeError, OverflowError, get_user_model().DoesNotExist):
        return JsonResponse({"detail": "Link inválido ou expirado."}, status=400)
    if not default_token_generator.check_token(user, payload.get("token", "")):
        return JsonResponse({"detail": "Link inválido ou expirado."}, status=400)
    password = payload.get("password", "")
    if not isinstance(password, str):
        return JsonResponse({"detail": "Informe uma senha válida."}, status=400)
    try:
        validate_password(password, user)
    except ValidationError as error:
        return JsonResponse({"detail": list(error.messages)}, status=400)
    user.set_password(password)
    user.failed_login_attempts = 0
    user.login_failure_window_started = None
    user.login_locked_until = None
    user.save(
        update_fields=[
            "password",
            "failed_login_attempts",
            "login_failure_window_started",
            "login_locked_until",
        ]
    )
    return JsonResponse({"detail": "Senha redefinida. Entre com a nova senha."})


@csrf_protect
def session_logout(request):
    if request.method != "POST":
        return JsonResponse({"detail": "Método não permitido."}, status=405)
    logout(request)
    return JsonResponse({"status": "ok"})


class TenantViewSet(viewsets.ModelViewSet):
    serializer_class = TenantSerializer
    http_method_names = ["get", "post", "patch", "head", "options"]

    def get_queryset(self):
        return Tenant.objects.filter(
            memberships__user=self.request.user, memberships__is_active=True
        ).distinct()

    def get_permissions(self):
        if self.action in {"list", "retrieve", "create"}:
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated(), CanManageTenant()]

    @transaction.atomic
    def perform_create(self, serializer):
        tenant = serializer.save()
        AuditEvent.objects.create(
            tenant=tenant,
            actor=self.request.user,
            action="tenant.created",
            object_type="Tenant",
            object_id=str(tenant.pk),
        )

    @transaction.atomic
    def perform_update(self, serializer):
        tenant = serializer.save()
        AuditEvent.objects.create(
            tenant=tenant,
            actor=self.request.user,
            action="tenant.updated",
            object_type="Tenant",
            object_id=str(tenant.pk),
        )
