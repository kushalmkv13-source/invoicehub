from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Customer
from .serializers import CustomerSerializer
from authentication.audit import create_audit_log

class CustomerViewSet(viewsets.ModelViewSet):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class=CustomerSerializer; permission_classes=[IsAuthenticated]
    filterset_fields=["organization","state","is_archived"]; search_fields=["full_name","business_name","phone","email","gst_number"]; ordering_fields=["full_name","created_at"]
    def get_queryset(self):
        return Customer.objects.filter(organization__members__user=self.request.user, organization__members__is_active=True).distinct().order_by("-id")
    def perform_create(self, serializer):
        org=serializer.validated_data.get("organization")
        if not org or not org.members.filter(user=self.request.user,is_active=True).exists():
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Select an organization you belong to.")
        obj=serializer.save(user=self.request.user); create_audit_log(request=self.request,user=self.request.user,action="CUSTOMER_CREATED",description=f"Customer {obj.full_name} created")
    def perform_update(self, serializer): serializer.save(user=self.request.user)
