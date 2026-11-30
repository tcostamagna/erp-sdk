from rest_framework.routers import DefaultRouter

from .views import CentroCostoViewSet, RubroViewSet, TerceroViewSet

router = DefaultRouter(trailing_slash=False)
router.register("terceros", TerceroViewSet)
router.register("centros-costo", CentroCostoViewSet)
router.register("rubros", RubroViewSet)

urlpatterns = router.urls
