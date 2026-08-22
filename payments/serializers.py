from decimal import Decimal
from django.db import transaction
from rest_framework import serializers
from .models import Payment
class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model=Payment; fields="__all__"; read_only_fields=["received_by","created_at"]
    def validate_invoice(self,invoice):
        if not invoice.organization or not invoice.organization.members.filter(user=self.context["request"].user,is_active=True).exists(): raise serializers.ValidationError("Invalid invoice.")
        return invoice
    def validate(self,attrs):
        invoice=attrs.get("invoice",getattr(self.instance,"invoice",None)); amount=attrs.get("amount",getattr(self.instance,"amount",Decimal("0"))); status=attrs.get("status",getattr(self.instance,"status","completed"))
        if invoice and status=="completed":
            previous = self.instance.amount if self.instance and self.instance.status=="completed" else Decimal("0")
            available = invoice.balance_due + previous
            if amount > available: raise serializers.ValidationError({"amount":f"Payment exceeds balance due ({available})."})
        return attrs
