from django.conf import settings
from django.db import models
from organizations.models import Organization
class Vendor(models.Model):
 organization=models.ForeignKey(Organization,on_delete=models.CASCADE,related_name="vendors"); name=models.CharField(max_length=180); gstin=models.CharField(max_length=15,blank=True); email=models.EmailField(blank=True); phone=models.CharField(max_length=20,blank=True); address=models.TextField(blank=True)
 def __str__(self): return self.name
class Expense(models.Model):
 organization=models.ForeignKey(Organization,on_delete=models.CASCADE,related_name="expenses"); vendor=models.ForeignKey(Vendor,on_delete=models.SET_NULL,null=True,blank=True,related_name="expenses"); created_by=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT); category=models.CharField(max_length=100); description=models.CharField(max_length=255); amount=models.DecimalField(max_digits=14,decimal_places=2); tax_amount=models.DecimalField(max_digits=14,decimal_places=2,default=0); expense_date=models.DateField(); attachment=models.FileField(upload_to="expenses/",blank=True,null=True); created_at=models.DateTimeField(auto_now_add=True)
 class Meta: indexes=[models.Index(fields=["organization","expense_date"])]
