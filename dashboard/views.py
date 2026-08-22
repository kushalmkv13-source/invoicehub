from django.db.models import Sum
from django.db.models.functions import ExtractMonth
from django.contrib.auth.models import User
from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication

from invoices.models import Invoice
from customers.models import Customer
from products.models import Product
from authentication.models import UserSession
from reports.models import GeneratedReport


# ==========================================
# USER DASHBOARD
# ==========================================

class DashboardView(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        user = request.user

        # ==========================================
        # USER INVOICES
        # ==========================================

        user_invoices = Invoice.objects.filter(
            user=user
        )

        # ==========================================
        # INVOICE COUNTS
        # ==========================================

        total_invoices = user_invoices.count()

        paid_invoices = user_invoices.filter(
            status="paid"
        ).count()

        unpaid_invoices = user_invoices.filter(
            status__in=[
                "issued",
                "partially_paid",
                "overdue"
            ]
        ).count()

        draft_invoices = user_invoices.filter(
            status="draft"
        ).count()

        # ==========================================
        # PAID INVOICES
        # Revenue is calculated ONLY from
        # completed/paid invoices
        # ==========================================

        paid_queryset = user_invoices.filter(
            status="paid"
        )

        # ==========================================
        # TOTAL REVENUE
        # ==========================================

        total_revenue = (
            paid_queryset.aggregate(
                total=Sum("grand_total")
            )["total"] or 0
        )

        # ==========================================
        # CUSTOMERS
        # ==========================================

        total_customers = Customer.objects.filter(
            user=user
        ).count()

        # ==========================================
        # PRODUCTS
        # ==========================================

        total_products = Product.objects.filter(
            user=user
        ).count()

        # ==========================================
        # MONTHLY REVENUE
        # ONLY PAID INVOICES
        # ==========================================

        monthly = [0] * 12

        monthly_data = (
            paid_queryset
            .annotate(
                month=ExtractMonth("invoice_date")
            )
            .values("month")
            .annotate(
                total=Sum("grand_total")
            )
            .order_by("month")
        )

        for item in monthly_data:

            if item["month"]:

                monthly[
                    item["month"] - 1
                ] = float(
                    item["total"] or 0
                )

        # ==========================================
        # MONTH NAMES
        # ==========================================

        month_names = [
            "Jan",
            "Feb",
            "Mar",
            "Apr",
            "May",
            "Jun",
            "Jul",
            "Aug",
            "Sep",
            "Oct",
            "Nov",
            "Dec"
        ]

        # ==========================================
        # REVENUE CHART
        # ==========================================

        revenue_chart = []

        for index in range(12):

            revenue_chart.append({
                "month": month_names[index],
                "amount": round(
                    monthly[index],
                    2
                )
            })

        # ==========================================
        # ANALYTICS CHART
        # ==========================================

        analytics_chart = []

        for index in range(12):

            revenue = monthly[index]

            # Existing dashboard/report structure
            # uses 30% as expense estimation.
            expenses = revenue * 0.30

            profit = revenue - expenses

            analytics_chart.append({

                "month":
                    month_names[index],

                "revenue":
                    round(
                        revenue,
                        2
                    ),

                "expenses":
                    round(
                        expenses,
                        2
                    ),

                "profit":
                    round(
                        profit,
                        2
                    )
            })

        # ==========================================
        # MONTHLY TABLE
        # ==========================================

        monthly_table = []

        previous_revenue = None

        for index in range(12):

            revenue = monthly[index]

            expenses = revenue * 0.30

            profit = revenue - expenses

            month_number = index + 1

            # ======================================
            # GST FOR MONTH
            # ======================================

            month_gst = (
                paid_queryset
                .filter(
                    invoice_date__month=month_number
                )
                .aggregate(
                    total=Sum("gst_amount")
                )["total"] or 0
            )

            # ======================================
            # GROWTH
            # ======================================

            if previous_revenue is None:

                growth = 0

            elif previous_revenue == 0:

                growth = 0

            else:

                growth = (
                    (
                        revenue -
                        previous_revenue
                    )
                    /
                    previous_revenue
                ) * 100

            monthly_table.append({

                "month":
                    month_names[index],

                "revenue":
                    round(
                        revenue,
                        2
                    ),

                "expenses":
                    round(
                        expenses,
                        2
                    ),

                "profit":
                    round(
                        profit,
                        2
                    ),

                "gst":
                    round(
                        float(month_gst),
                        2
                    ),

                "growth":
                    round(
                        growth,
                        2
                    )
            })

            previous_revenue = revenue

        # ==========================================
        # GST CHART
        # ==========================================

        cgst_total = (
            paid_queryset.aggregate(
                total=Sum("cgst_amount")
            )["total"] or 0
        )

        sgst_total = (
            paid_queryset.aggregate(
                total=Sum("sgst_amount")
            )["total"] or 0
        )

        igst_total = (
            paid_queryset.aggregate(
                total=Sum("igst_amount")
            )["total"] or 0
        )

        gst_chart = {

            "cgst":
                float(cgst_total),

            "sgst":
                float(sgst_total),

            "igst":
                float(igst_total)
        }

        # ==========================================
        # BEST SALES MONTH
        # ==========================================

        best_sales_month = "-"

        if max(monthly) > 0:

            best_index = monthly.index(
                max(monthly)
            )

            best_sales_month = (
                month_names[best_index]
            )

        # ==========================================
        # TODAY REVENUE
        # ==========================================

        today = timezone.localdate()

        today_revenue = (
            paid_queryset
            .filter(
                invoice_date=today
            )
            .aggregate(
                total=Sum("grand_total")
            )["total"] or 0
        )

        # ==========================================
        # CURRENT MONTH REVENUE
        # ==========================================

        current_month_revenue = (
            paid_queryset
            .filter(
                invoice_date__year=today.year,
                invoice_date__month=today.month
            )
            .aggregate(
                total=Sum("grand_total")
            )["total"] or 0
        )

        # ==========================================
        # RECENT INVOICES
        # ==========================================

        recent_invoices = []

        invoices = (
            user_invoices
            .select_related("customer")
            .order_by("-created_at")[:5]
        )

        for invoice in invoices:

            recent_invoices.append({

                "id":
                    invoice.id,

                "invoice_number":
                    invoice.invoice_number,

                "customer":
                    invoice.customer.full_name
                    if invoice.customer
                    else "",

                "amount":
                    float(
                        invoice.grand_total
                    ),

                "status":
                    invoice.status,

                "invoice_date":
                    invoice.invoice_date.isoformat()
                    if invoice.invoice_date
                    else None
            })

        # ==========================================
        # RESPONSE
        # ==========================================

        return Response({

            # ======================================
            # DASHBOARD CARDS
            # ======================================

            "total_revenue":
                float(total_revenue),

            "total_invoices":
                total_invoices,

            "total_customers":
                total_customers,

            "total_products":
                total_products,

            # ======================================
            # PAYMENT STATUS
            # ======================================

            "paid_invoices":
                paid_invoices,

            "unpaid_invoices":
                unpaid_invoices,

            "draft_invoices":
                draft_invoices,

            # ======================================
            # REVENUE
            # ======================================

            "today_revenue":
                float(today_revenue),

            "current_month_revenue":
                float(current_month_revenue),

            "monthly_revenue":
                monthly,

            # ======================================
            # REPORT / CHART DATA
            # ======================================

            "revenue_chart":
                revenue_chart,

            "analytics_chart":
                analytics_chart,

            "monthly_table":
                monthly_table,

            "gst_chart":
                gst_chart,

            # ======================================
            # BUSINESS INSIGHTS
            # ======================================

            "best_sales_month":
                best_sales_month,

            # ======================================
            # RECENT INVOICES
            # ======================================

            "recent_invoices":
                recent_invoices
        })


# ==========================================
# ADMIN DASHBOARD
# ==========================================

class AdminDashboardView(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        # ==========================================
        # ADMIN PERMISSION CHECK
        # ==========================================

        if not request.user.is_staff:

            return Response(
                {
                    "error":
                        "Access Denied"
                },
                status=403
            )

        # ==========================================
        # KPI DATA
        # ==========================================

        total_users = User.objects.count()

        active_users = User.objects.filter(
            is_active=True
        ).count()

        total_revenue = (
            Invoice.objects.aggregate(
                total=Sum("grand_total")
            )["total"] or 0
        )

        # ==========================================
        # GENERATED REPORTS
        # ==========================================

        total_reports = (
            GeneratedReport.objects.filter(
                status="Generated"
            ).count()
        )

        # ==========================================
        # RECENT REGISTRATIONS
        # ==========================================

        recent_users = (
            User.objects
            .order_by("-date_joined")[:5]
        )

        recent_data = []

        for user in recent_users:

            recent_data.append({

                "id":
                    user.id,

                "username":
                    user.username,

                "email":
                    user.email,

                "first_name":
                    user.first_name,

                "last_name":
                    user.last_name,

                "is_staff":
                    user.is_staff,

                "role":
                    "admin"
                    if user.is_staff
                    else "user"
            })

        # ==========================================
        # LOGGED-IN USERS
        # ==========================================

        online_sessions = (
            UserSession.objects
            .filter(
                is_online=True
            )
            .select_related("user")
            .order_by("-login_time")
        )

        logged_users = []

        for session in online_sessions:

            user = session.user

            logged_users.append({

                "id":
                    user.id,

                "username":
                    user.username,

                "email":
                    user.email,

                "first_name":
                    user.first_name,

                "last_name":
                    user.last_name,

                "role":
                    "admin"
                    if user.is_staff
                    else "user"
            })

        # ==========================================
        # MONTHLY REVENUE
        # ==========================================

        monthly = [0] * 12

        monthly_data = (
            Invoice.objects
            .annotate(
                month=ExtractMonth(
                    "invoice_date"
                )
            )
            .values("month")
            .annotate(
                total=Sum("grand_total")
            )
            .order_by("month")
        )

        for item in monthly_data:

            if item["month"]:

                monthly[
                    item["month"] - 1
                ] = float(
                    item["total"] or 0
                )

        # ==========================================
        # RECENT REPORTS
        # ==========================================

        recent_reports = []

        reports = (
            GeneratedReport.objects
            .select_related("generated_by")
            .order_by("-created_at")[:5]
        )

        for report in reports:

            recent_reports.append({

                "report_id":
                    report.report_id,

                "report_name":
                    report.report_name,

                "export_format":
                    report.export_format,

                "status":
                    report.status,

                "date":
                    timezone.localtime(
                        report.created_at
                    ).strftime(
                        "%d-%m-%Y"
                    ),

                "generated_by":
                    (
                        report.generated_by.username
                        if report.generated_by
                        else "Admin"
                    )
            })

        # ==========================================
        # SYSTEM LOGS
        # ==========================================

        system_logs = []

        for report in reports:

            system_logs.append({

                "title":
                    (
                        f"Report "
                        f"{report.report_id} "
                        f"generated"
                    ),

                "time":
                    timezone.localtime(
                        report.created_at
                    ).strftime(
                        "%d-%m-%Y %I:%M %p"
                    )
            })

        # ==========================================
        # RESPONSE
        # ==========================================

        return Response({

            "total_users":
                total_users,

            "active_users":
                active_users,

            "total_revenue":
                float(
                    total_revenue
                ),

            "reports":
                total_reports,

            "recent_users":
                recent_data,

            "logged_users":
                logged_users,

            "monthly_revenue":
                monthly,

            "recent_reports":
                recent_reports,

            "system_logs":
                system_logs
        })