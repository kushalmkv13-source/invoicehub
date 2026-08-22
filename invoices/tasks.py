from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone
from .models import Invoice

@shared_task
def mark_overdue_invoices():
    return Invoice.objects.filter(status="issued",due_date__lt=timezone.localdate(),balance_due__gt=0).update(status="overdue")

@shared_task(bind=True,autoretry_for=(Exception,),retry_backoff=True,max_retries=3)
def send_invoice_email(self, invoice_id, recipient):
    invoice=Invoice.objects.select_related("organization","customer").get(pk=invoice_id)
    send_mail(f"Invoice {invoice.invoice_number}",f"Your invoice total is {invoice.grand_total} and balance due is {invoice.balance_due}.",None,[recipient])
    return invoice.invoice_number
