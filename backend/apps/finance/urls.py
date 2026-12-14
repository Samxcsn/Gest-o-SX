from rest_framework.routers import DefaultRouter
from .views import ReceivableViewSet

router = DefaultRouter()
router.register("receivables", ReceivableViewSet, basename="receivable")
urlpatterns = router.urls
