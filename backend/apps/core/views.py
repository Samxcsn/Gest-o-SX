from django.db import connection
from rest_framework import permissions, viewsets
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.csrf import ensure_csrf_cookie, csrf_protect
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from apps.audit.models import AuditEvent
from apps.tenants.models import Tenant
from .permissions import CanManageTenant
from .serializers import TenantSerializer

@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def health(request):
    try:
        connection.ensure_connection()
    except Exception:
        return Response({"status": "unavailable", "service": "gestao-sx-api"}, status=503)
    return Response({"status": "ok", "service": "gestao-sx-api", "database": "connected"})

@ensure_csrf_cookie
def csrf(request):
    return JsonResponse({"csrfToken": get_token(request)})

@csrf_protect
def session_login(request):
    if request.method != "POST":
        return JsonResponse({"detail": "Método não permitido."}, status=405)
    import json
    try:
        payload = json.loads(request.body)
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"detail": "Corpo JSON inválido."}, status=400)
    user = authenticate(request, username=payload.get("email", "").strip().lower(), password=payload.get("password", ""))
    if user is None:
        return JsonResponse({"detail": "E-mail ou senha inválidos."}, status=400)
    login(request, user)
    return JsonResponse({"id": str(user.id), "email": user.email})

@csrf_protect
def session_register(request):
    if request.method != "POST":
        return JsonResponse({"detail": "Método não permitido."}, status=405)
    import json
    try:
        payload = json.loads(request.body)
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"detail": "Corpo JSON inválido."}, status=400)
    email = payload.get("email", "").strip().lower()
    password = payload.get("password", "")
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
        return JsonResponse({"detail": "Já existe uma conta com este e-mail."}, status=400)
    login(request, user)
    return JsonResponse({"id": str(user.id), "email": user.email}, status=201)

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
        return Tenant.objects.filter(memberships__user=self.request.user, memberships__is_active=True).distinct()
    def get_permissions(self):
        if self.action in {"list", "retrieve", "create"}:
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated(), CanManageTenant()]
    @transaction.atomic
    def perform_create(self, serializer):
        tenant = serializer.save()
        AuditEvent.objects.create(tenant=tenant, actor=self.request.user, action="tenant.created", object_type="Tenant", object_id=str(tenant.pk))
    @transaction.atomic
    def perform_update(self, serializer):
        tenant = serializer.save()
        AuditEvent.objects.create(tenant=tenant, actor=self.request.user, action="tenant.updated", object_type="Tenant", object_id=str(tenant.pk))
