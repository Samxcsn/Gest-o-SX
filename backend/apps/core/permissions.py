from rest_framework.permissions import BasePermission


class HasTenant(BasePermission):
    message = "Selecione uma empresa à qual você tem acesso."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and getattr(request, "tenant", None) is not None
        )


class CanManageTenant(BasePermission):
    message = "Apenas proprietário ou administrador pode alterar os dados da empresa."

    def has_permission(self, request, view):
        return HasTenant().has_permission(
            request, view
        ) and request.membership.role in {"owner", "admin"}


class CanWriteTenant(BasePermission):
    message = "Seu perfil é somente leitura nesta empresa."

    def has_permission(self, request, view):
        return (
            HasTenant().has_permission(request, view)
            and request.membership.role != "read_only"
        )


class CanManageFinance(BasePermission):
    message = "Você não tem permissão para registrar movimentações financeiras."

    def has_permission(self, request, view):
        return HasTenant().has_permission(
            request, view
        ) and request.membership.role in {"owner", "admin", "manager", "finance"}
