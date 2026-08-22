from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Organization,OrganizationMember
from .serializers import OrganizationSerializer,OrganizationMemberSerializer
class OrganizationViewSet(viewsets.ModelViewSet):
 serializer_class=OrganizationSerializer; permission_classes=[IsAuthenticated]; search_fields=["name","legal_name","gstin"]
 def get_queryset(self): return Organization.objects.filter(members__user=self.request.user,members__is_active=True).distinct()
 def perform_create(self,serializer):
  org=serializer.save(created_by=self.request.user); OrganizationMember.objects.create(organization=org,user=self.request.user,role="owner")
class OrganizationMemberViewSet(viewsets.ModelViewSet):
 serializer_class=OrganizationMemberSerializer; permission_classes=[IsAuthenticated]
 def get_queryset(self): return OrganizationMember.objects.filter(organization__members__user=self.request.user,organization__members__is_active=True).select_related("user","organization").distinct()
