from celery import shared_task
@shared_task
def generate_report_task(report_id):
    from .models import GeneratedReport
    report=GeneratedReport.objects.get(pk=report_id)
    return report.report_id
