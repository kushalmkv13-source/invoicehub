from rest_framework import serializers
from .models import Vendor,Expense
class VendorSerializer(serializers.ModelSerializer):
 class Meta: model=Vendor; fields="__all__"
class ExpenseSerializer(serializers.ModelSerializer):
 class Meta: model=Expense; fields="__all__"; read_only_fields=["created_by","created_at"]
