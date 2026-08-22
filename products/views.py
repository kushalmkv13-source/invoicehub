from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Product
from .serializers import ProductSerializer
class ProductViewSet(viewsets.ModelViewSet):
    serializer_class=ProductSerializer; permission_classes=[IsAuthenticated]
    filterset_fields=["organization","item_type","is_active","category"]; search_fields=["product_name","sku","hsn_code","barcode"]; ordering_fields=["product_name","price","stock","created_at"]
    def get_queryset(self): return Product.objects.filter(organization__members__user=self.request.user,organization__members__is_active=True).distinct().order_by("-id")
    def perform_create(self,serializer):
        org=serializer.validated_data.get("organization")
        if not org or not org.members.filter(user=self.request.user,is_active=True).exists():
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Select an organization you belong to.")
        serializer.save(user=self.request.user)
    def perform_update(self,serializer): serializer.save(user=self.request.user)
