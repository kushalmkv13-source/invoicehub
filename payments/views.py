from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Payment
from .serializers import PaymentSerializer
class PaymentViewSet(viewsets.ModelViewSet):
 serializer_class=PaymentSerializer; permission_classes=[IsAuthenticated]; filterset_fields=["method","status","invoice"]
 def get_queryset(self): return Payment.objects.filter(invoice__organization__members__user=self.request.user,invoice__organization__members__is_active=True).select_related("invoice").distinct()
 def perform_create(self,serializer): serializer.save(received_by=self.request.user)
