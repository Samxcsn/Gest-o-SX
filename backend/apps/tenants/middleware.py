from django.http import JsonResponse
from .models import Membership

class TenantMiddleware:
    """Resolve X-Tenant-ID only after validating active membership."""
    def __init__(self, get_response):
        self.get_response = get_response
    def __call__(self, request):
        request.tenant = None
        tenant_id = request.headers.get("X-Tenant-ID")
        if tenant_id and request.user.is_authenticated:
            membership = Membership.objects.select_related("tenant").filter(tenant_id=tenant_id, user=request.user, is_active=True).first()
            if membership:
                request.tenant, request.membership = membership.tenant, membership
            elif request.path.startswith("/api/") and request.path != "/api/tenants/":
                return JsonResponse({"detail": "Empresa não encontrada ou acesso não autorizado."}, status=403)
        return self.get_response(request)
