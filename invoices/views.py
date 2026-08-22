from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Invoice,CreditNote
from .serializers import InvoiceSerializer,CreditNoteSerializer
class InvoiceViewSet(viewsets.ModelViewSet):
 serializer_class=InvoiceSerializer; permission_classes=[IsAuthenticated]; filterset_fields=["status","organization","customer","invoice_date"]; search_fields=["invoice_number","customer__full_name"]; ordering_fields=["invoice_date","grand_total","created_at"]
 def get_queryset(self): return Invoice.objects.filter(organization__members__user=self.request.user,organization__members__is_active=True).select_related("organization","customer").prefetch_related("items","payments").distinct()
class CreditNoteViewSet(viewsets.ModelViewSet):
 serializer_class=CreditNoteSerializer; permission_classes=[IsAuthenticated]
 def get_queryset(self): return CreditNote.objects.filter(invoice__organization__members__user=self.request.user,invoice__organization__members__is_active=True).distinct()
