from rest_framework.routers import DefaultRouter
from .views import InventoryBalanceViewSet, InventoryMovementViewSet

router = DefaultRouter()
router.register("balances", InventoryBalanceViewSet, basename="inventory-balance")
router.register("movements", InventoryMovementViewSet, basename="inventory-movement")
urlpatterns = router.urls
