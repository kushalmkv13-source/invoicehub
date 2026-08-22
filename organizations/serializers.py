from rest_framework import serializers
from .models import Organization,OrganizationMember
class OrganizationMemberSerializer(serializers.ModelSerializer):
 username=serializers.CharField(source="user.username",read_only=True); email=serializers.EmailField(source="user.email",read_only=True)
 class Meta: model=OrganizationMember; fields=["id","user","username","email","role","is_active","joined_at"]; read_only_fields=["joined_at"]
class OrganizationSerializer(serializers.ModelSerializer):
 members=OrganizationMemberSerializer(many=True,read_only=True)
 class Meta: model=Organization; fields="__all__"; read_only_fields=["id","created_by","next_invoice_number","created_at","updated_at"]
