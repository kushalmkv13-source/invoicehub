from rest_framework.routers import DefaultRouter
from .views import VendorViewSet,ExpenseViewSet
router=DefaultRouter(); router.register("vendors",VendorViewSet,basename="vendor"); router.register("",ExpenseViewSet,basename="expense")
urlpatterns=router.urls
