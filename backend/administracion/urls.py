from rest_framework.routers import DefaultRouter

from .views import ComprobanteViewSet

router = DefaultRouter(trailing_slash=False)
router.register("comprobantes", ComprobanteViewSet)

urlpatterns = router.urls
