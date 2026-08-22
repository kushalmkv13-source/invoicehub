from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Vendor,Expense
from .serializers import VendorSerializer,ExpenseSerializer
class ScopedMixin:
 def valid_org(self,obj): return obj.organization.members.filter(user=self.request.user,is_active=True).exists()
class VendorViewSet(ScopedMixin,viewsets.ModelViewSet):
 serializer_class=VendorSerializer; permission_classes=[IsAuthenticated]
 def get_queryset(self): return Vendor.objects.filter(organization__members__user=self.request.user,organization__members__is_active=True).distinct()
 def perform_create(self,s):
  if not self.valid_org(s.validated_data["organization"]): from rest_framework.exceptions import PermissionDenied; raise PermissionDenied()
  s.save()
class ExpenseViewSet(ScopedMixin,viewsets.ModelViewSet):
 serializer_class=ExpenseSerializer; permission_classes=[IsAuthenticated]; filterset_fields=["organization","category","expense_date"]
 def get_queryset(self): return Expense.objects.filter(organization__members__user=self.request.user,organization__members__is_active=True).distinct()
 def perform_create(self,s):
  if not self.valid_org(s.validated_data["organization"]): from rest_framework.exceptions import PermissionDenied; raise PermissionDenied()
  s.save(created_by=self.request.user)
