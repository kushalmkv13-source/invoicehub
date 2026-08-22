from decimal import Decimal
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from invoices.models import Invoice
class Payment(models.Model):
 METHOD_CHOICES=[("cash","Cash"),("upi","UPI"),("bank","Bank Transfer"),("card","Card"),("cheque","Cheque")]; STATUS_CHOICES=[("pending","Pending"),("completed","Completed"),("refunded","Refunded"),("failed","Failed")]
 invoice=models.ForeignKey(Invoice,on_delete=models.PROTECT,related_name="payments"); received_by=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name="payments_received"); amount=models.DecimalField(max_digits=14,decimal_places=2,validators=[MinValueValidator(Decimal("0.01"))]); method=models.CharField(max_length=20,choices=METHOD_CHOICES); reference=models.CharField(max_length=100,blank=True); paid_at=models.DateTimeField(); status=models.CharField(max_length=20,choices=STATUS_CHOICES,default="completed"); notes=models.TextField(blank=True); created_at=models.DateTimeField(auto_now_add=True)
 def save(self,*args,**kwargs): super().save(*args,**kwargs); self.invoice.recalculate()
 def delete(self,*args,**kwargs): inv=self.invoice; super().delete(*args,**kwargs); inv.recalculate()
