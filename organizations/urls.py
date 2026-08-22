from rest_framework.routers import DefaultRouter
from .views import OrganizationViewSet,OrganizationMemberViewSet
router=DefaultRouter(); router.register("",OrganizationViewSet,basename="organization"); router.register("members",OrganizationMemberViewSet,basename="organization-member")
urlpatterns=router.urls
