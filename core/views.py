import matplotlib.pyplot as plt
from io import BytesIO
import base64
import pandas as pd
import datetime
from django.db.models import Q, Sum
from .forms import RoomForm
from django.urls import reverse
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from django.core.paginator import Paginator
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from rest_framework import viewsets
from .models import Tenant, Room, Payment, Invoice
from .serializers import TenantSerializer, RoomSerializer, PaymentSerializer, InvoiceSerializer
from rest_framework.decorators import action
from rest_framework.response import Response
from django.http import FileResponse, HttpResponse, JsonResponse
from .services.invoice_generator import generate_invoice
from .services.messaging import send_invoice_email, send_invoice_whatsapp
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.models import User
from django.contrib.auth import views as auth_views
from django.db.models import Sum
from datetime import datetime
from datetime import date

class TenantViewSet(viewsets.ModelViewSet):
    queryset = Tenant.objects.all()
    #serializer_class = TenantSerializer

    @action(detail=True, methods=['get'])
    def rent_info(self, request, pk=None):
        tenant = self.get_object()
        return Response({"monthly_rent": float(tenant.monthly_rent)})


class RoomViewSet(viewsets.ModelViewSet):
    queryset = Room.objects.all()
    serializer_class = RoomSerializer

class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer

class InvoiceViewSet(viewsets.ModelViewSet):
    queryset = Invoice.objects.all()
    serializer_class = InvoiceSerializer


    @action(detail=True, methods=['get'])
    def download_pdf(self, request, pk=None):
        invoice = self.get_object()
        tenant = invoice.tenant
        payment = invoice.payment
        file_path = generate_invoice(invoice, tenant, payment)
        return FileResponse(open(file_path, 'rb'), as_attachment=True, filename=f"{invoice.invoice_number}.pdf")

    @action(detail=True, methods=['post'])
    def email_invoice(self, request, pk=None):
        invoice = self.get_object()
        tenant = invoice.tenant
        payment = invoice.payment
        file_path = generate_invoice(invoice, tenant, payment)

        send_invoice_email(
            tenant.email,
            f"Rent Invoice - {invoice.tenant.full_name}",
            "Please find attached your PG invoice.",
            file_path
        )
        return Response({"status": "Invoice emailed successfully"})

    @action(detail=True, methods=['post'])
    def whatsapp_invoice(self, request, pk=None):
        invoice = self.get_object()
        tenant = invoice.tenant
        payment = invoice.payment
        file_path = generate_invoice(invoice, tenant, payment)

        send_invoice_whatsapp(tenant.phone_number, file_path)
        return Response({"status": "Invoice sent via WhatsApp successfully"})


from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Tenant, Room


def is_admin(user):
    return user.is_staff

#<---------------- Tenant Details ---------------------------->

# 1. Tenant List
@login_required
@user_passes_test(is_admin)
def tenant_list(request):
    tenants = Tenant.objects.all()
    query = request.GET.get("query", "").strip()
    filter_by = request.GET.get("filter_by", "name")

    if query:
        if filter_by == "name":
            tenants = tenants.filter(full_name__icontains=query)
        elif filter_by == "phone":
            tenants = tenants.filter(phone_number__icontains=query)
        elif filter_by == "room":
            tenants = tenants.filter(room_number__room_number__icontains=query)
        elif filter_by == "joining_date":
            tenants = tenants.filter(joining_date__icontains=query)

    # AJAX response → JSON
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        data = list(tenants.values(
            "id", "full_name", "email", "phone_number", "aadhaar_number",
            "joining_date", "monthly_rent", "security_deposit",
            "room_number__room_number", "status"
        ))
        return JsonResponse({"tenants": data})
    return render(request, "tenants.html", {"tenants": tenants})

# 2. Tenant Add
@login_required
@user_passes_test(is_admin)
def tenant_add(request):
    if request.method == "POST":
        room_no = request.POST.get("room_number")

        room = Room.objects.get(room_number=room_no)

        # Check room capacity
        if room.remaining_beds <= 0:
            messages.error(
                request,
                f"Room {room.room_number} is full. Please select another room."
            )

            rooms = Room.objects.all()

            return render(
                request,
                "tenant_form.html",
                {"rooms": rooms}
            )
        
        Tenant.objects.create(
            full_name=request.POST["full_name"],
            email=request.POST["email"],
            phone_number=request.POST["phone_number"],
            aadhaar_number=request.POST.get("aadhaar_number", " -- "),
            emergency_contact=request.POST.get("emergency_contact", " -- "),
            address=request.POST["address"],
            joining_date=request.POST["joining_date"],
            monthly_rent=request.POST["monthly_rent"],
            security_deposit=request.POST["security_deposit"],
            due_date=request.POST["due_date"],
            room_number_id=request.POST.get("room_number")
        )
        return redirect("tenant_list")
    rooms = Room.objects.all()
    return render(request, "tenant_form.html", {"rooms": rooms})

# 3. Tenant Update
@login_required
@user_passes_test(is_admin)
def tenant_update(request, tenant_id):
    tenant = get_object_or_404(Tenant, id=tenant_id)
    if request.method == "POST":
        tenant.full_name = request.POST['full_name']
        tenant.email = request.POST['email']
        tenant.phone_number = request.POST['phone_number']
        tenant.aadhaar_number = request.POST['aadhaar_number']
        tenant.emergency_contact = request.POST['emergency_contact']
        tenant.address = request.POST['address']
        tenant.joining_date = request.POST['joining_date']
        tenant.monthly_rent = request.POST['monthly_rent']
        tenant.security_deposit = request.POST['security_deposit']
        tenant.due_date = request.POST['due_date']
        tenant.room_number_id = request.POST['room_number']
        tenant.save()
        return redirect('tenant_list')
    rooms = Room.objects.all()
    return render(request, "tenant_update.html", {"tenant": tenant, "rooms": rooms})

# 4. Tenant Delete
@login_required
@user_passes_test(is_admin)
def tenant_delete(request, tenant_id):
    tenant = get_object_or_404(Tenant, id=tenant_id)
    if request.method == "POST":
        tenant.delete()
        return redirect('tenant_list')
    return render(request, "tenant_delete.html", {"tenant": tenant})


#<---------------- Room  Details ---------------------------->

# 1. Room List
@login_required
@user_passes_test(is_admin)
def room_list(request):
    query = request.GET.get("q")              # search keyword
    status_filter = request.GET.get("status") # filter by status
    beds_filter = request.GET.get("beds")     # filter by bed count

    rooms = Room.objects.all().order_by("room_number")

    # Search by room number or bed counts
    if query:
        rooms = rooms.filter(
            Q(room_number__icontains=query) |
            Q(number_of_beds__icontains=query) |
            Q(occupied_beds__icontains=query)
        )

    # Filter by status
    if status_filter:
        rooms = rooms.filter(status=status_filter)

    # Filter by bed count
    if beds_filter:
        rooms = rooms.filter(number_of_beds=beds_filter)

    # AJAX JSON response
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        data = []
        for r in rooms:
            data.append({
                "id": r.id,
                "room_number": r.room_number,
                "number_of_beds": r.number_of_beds,
                "occupied_beds": r.occupied_beds,
                "remaining_beds": r.number_of_beds - r.occupied_beds,  # ✅ computed here
                "status": r.status,
            })
        return JsonResponse({"rooms": data})

    return render(request, "rooms.html", {"rooms": rooms})

# 2. Room Add
@login_required
@user_passes_test(is_admin)
def room_add(request):
    if request.method == "POST":
        form = RoomForm(request.POST)
        if form.is_valid():
            form.save()  # remaining_beds auto-calculated in model
            return redirect("room_list")
    else:
        form = RoomForm()
    return render(request, "room_form.html", {"form": form})


# 3. Room Update
@login_required
@user_passes_test(is_admin)
def room_update(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    if request.method == "POST":
        room.room_number = request.POST["room_number"]
        room.number_of_beds = request.POST["number_of_beds"]
        room.occupied_beds = request.POST["occupied_beds"]
        room.status = request.POST["status"]
        room.save()
        return redirect('room_list')
    return render(request, "room_update.html", {"room": room})

# 4. Room Delete
@login_required
@user_passes_test(is_admin)
def room_delete(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    if request.method == "POST":
        room.delete()
        return redirect('room_list')
    return render(request, "room_delete.html", {"room": room})


#<---------------- Payment Details ---------------------------->


# 1. Payment List
@login_required
@user_passes_test(is_admin)
def payment_list(request):
    query = request.GET.get("q")
    date_filter = request.GET.get("date")
    status_filter = request.GET.get("status")
    
    payments = Payment.objects.select_related("tenant__room_number").all().order_by("-payment_date")
    
    if query:
        payments = payments.filter(
            Q(tenant__full_name__icontains=query) |
            Q(tenant__room_number__room_number__icontains=query) |
            Q(total_amount__icontains=query) |
            Q(payment_method__icontains=query)
        )

    if date_filter:
        payments = payments.filter(payment_date=date_filter)

    if status_filter:
        payments = payments.filter(is_received=(status_filter == "Paid"))

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        data = []
        for p in payments:
            data.append({
                "id": p.id,
                "tenant": p.tenant.full_name,
                "room_number": p.tenant.room_number.room_number,
                "rent": p.rent,
                "total_amount": p.total_amount,
                "payment_date": p.payment_date.strftime("%Y-%m-%d"),
                "payment_method": p.payment_method,
                "status": "Paid" if p.is_received else "Not Paid",
            })
        return JsonResponse({"payments": data})

    return render(request, "payments.html")


# 2. Payment Add
@login_required
@user_passes_test(is_admin)
def payment_add(request):
    if request.method == "POST":
        payment = Payment.objects.create(
            tenant_id=request.POST['tenant'],
            rent=request.POST['rent'],
            previous_due=request.POST['previous_due'],
            extra_charges=request.POST['extra_charges'],
            discount=request.POST['discount'],
            total_amount=request.POST['total_amount'],
            payment_date=request.POST['payment_date'],
            payment_method=request.POST['payment_method'],
            is_received=request.POST['is_received'] == "True"
        )

        return redirect('payment_list')

    tenants = Tenant.objects.all()
    return render(request, "payment_form.html", {"tenants": tenants})


# 3. Payment Update
@login_required
def payment_update(request, id):
    payment = Payment.objects.get(id=id)
    tenants = Tenant.objects.all()

    if request.method == "POST":
        payment.tenant_id = request.POST.get("tenant")
        payment.total_amount = request.POST.get("amount")
        payment.payment_method = request.POST.get ("payment_method", payment.payment_method)
        payment.is_received = request.POST.get("is_received") == "True"
        payment.save()
        return redirect("payment_list")

    return render(request, "payment_update.html", {"payment": payment, "tenants": tenants})




# 4. Payment Delete
@login_required
@user_passes_test(is_admin)
def payment_delete(request, payment_id):
    payment = get_object_or_404(Payment, id=payment_id)
    if request.method == "POST":
        payment.delete()
        return redirect('payment_list')
    return render(request, "payment_delete.html", {"payment": payment})


#<-------------------- Invoice Details ----------------------------->


# 1. Invoice List
@login_required
@user_passes_test(is_admin)
def invoice_list(request):
    query = request.GET.get("q")
    filter_type = request.GET.get("filter")
    date_filter = request.GET.get("date")
    status_filter = request.GET.get("status")

    invoices = Invoice.objects.select_related("tenant__room_number").all().order_by("-created_at")
    
    if query:
        if filter_type == "tenant":
            invoices = invoices.filter(tenant__full_name__icontains=query)
        elif filter_type == "invoice":
            invoices = invoices.filter(invoice_number__icontains=query)

    if date_filter:
        invoices = invoices.filter(created_at=date_filter)

    if status_filter:
        invoices = invoices.filter(is_paid=(status_filter == "Paid"))

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        data = []
        for inv in invoices:
            data.append({
                "id": inv.id,
                "invoice_number": inv.invoice_number,
                "tenant": inv.tenant.full_name,
                "room_number": inv.tenant.room_number.room_number,
                "amount_paid": inv.payment.total_amount,
                "pg_name": inv.pg_name,
                "payment_date": inv.payment.payment_date.strftime("%Y-%m-%d") if inv.payment.payment_date else "",
                "status": "Paid" if inv.payment.is_received else "Unpaid",
                "update_url": reverse("invoice_update", args=[inv.id]),
                "delete_url": reverse("invoice_delete", args=[inv.id]),
                "pdf_url": reverse("invoice-download-pdf", args=[inv.id]),
            })
        return JsonResponse({"invoices": data})

    return render(request, "invoices.html")


# 2. Invoice Add
@login_required
@user_passes_test(is_admin)
def invoice_add(request):
    if request.method == "POST":
        return redirect('invoice_list')
    tenants = Tenant.objects.all()
    payments = Payment.objects.all()
    return render(request, "invoice_form.html", {"tenants": tenants, "payments": payments})

# 3. Invoice Update
@login_required
@user_passes_test(is_admin)
def invoice_update(request, invoice_id):
    invoice = get_object_or_404(Invoice, id=invoice_id)
    if request.method == "POST":
        invoice.tenant_id = request.POST['tenant']
        invoice.payment_id = request.POST['payment']
        invoice.pg_name = request.POST['pg_name']
        invoice.save()
        return redirect('invoice_list')
    tenants = Tenant.objects.all()
    payments = Payment.objects.all()
    return render(request, "invoice_update.html", {"invoice": invoice, "tenants": tenants, "payments": payments})

# 4. Invoice Delete
@login_required
@user_passes_test(is_admin)
def invoice_delete(request, invoice_id):
    invoice = get_object_or_404(Invoice, id=invoice_id)
    if request.method == "POST":
        invoice.delete()
        return redirect('invoice_list')
    return render(request, "invoice_delete.html", {"invoice": invoice})



@login_required
@user_passes_test(is_admin)

def payment_analysis(request):
    selected_month = request.GET.get("month")
    selected_year = request.GET.get("year")

    payments = Payment.objects.all()

    if selected_month and selected_year:
        payments = payments.filter(
            payment_date__month=selected_month,
            payment_date__year=selected_year
        )

    total_collection = (
        payments.aggregate(
            total=Sum("total_amount")
        )["total"] or 0
    )

    context = {
        "payments": payments,
        "total_collection": total_collection,
        "selected_month": selected_month,
        "selected_year": selected_year,
        "years": range(2024, 2031),
    }

    return render(
        request,
        "analysis.html",
        context
    )


@login_required
@user_passes_test(is_admin)
def export_payments_excel(request):
    payments = Payment.objects.all().values(
        'tenant__full_name', 'rent', 'previous_due',
        'extra_charges', 'discount', 'total_amount',
        'payment_date', 'payment_method', 'is_received'
    )
    df = pd.DataFrame(payments)

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="payments.xlsx"'
    df.to_excel(response, index=False)
    return response

@login_required
@user_passes_test(is_admin)
def home_dashboard(request):
    if request.method == "POST":
        user = request.user
        user.first_name = request.POST.get("first_name", user.first_name)
        user.email = request.POST.get("email", user.email)
        user.save()
        messages.success(request, "Profile updated successfully!")

    # Password update
    if request.method == "POST" and "update_password" in request.POST:
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # keep user logged in
            messages.success(request, "Password updated successfully!")
        else:
            messages.error(request, "Please correct the errors below.")

    today = date.today()

    # Lifetime totals
    lifetime_collected = Payment.objects.filter(is_received=True).aggregate(
        Sum("total_amount")
    )["total_amount__sum"] or 0

    # Lifetime expected = sum of all tenants' rents (ever)
    lifetime_expected = Tenant.objects.aggregate(
        Sum("monthly_rent")
    )["monthly_rent__sum"] or 0

    lifetime_pending = lifetime_expected - lifetime_collected

    # Monthly totals (current month/year)
    monthly_collected = Payment.objects.filter(
        is_received=True,
        payment_date__year=today.year,
        payment_date__month=today.month
    ).aggregate(Sum("total_amount"))["total_amount__sum"] or 0

    # Monthly expected = sum of all tenants' rents (for current month)
    monthly_expected = Tenant.objects.aggregate(
        Sum("monthly_rent")
    )["monthly_rent__sum"] or 0

    monthly_pending = monthly_expected - monthly_collected

    # Other stats
    total_tenants = Tenant.objects.count()
    total_rooms = Room.objects.count()
    tenants_paid = Payment.objects.filter(is_received=True).values('tenant').distinct().count()
    invoices_generated = Invoice.objects.count()

    context = {
        "lifetime_collected": lifetime_collected,
        "lifetime_pending": lifetime_pending,
        "lifetime_expected": lifetime_expected,
        "monthly_collected": monthly_collected,
        "monthly_pending": monthly_pending,
        "monthly_expected": monthly_expected,
        "total_tenants": total_tenants,
        "total_rooms": total_rooms,
        "tenants_paid": tenants_paid,
        "invoices_generated": invoices_generated,
    }
    return render(request, "home.html", context)



def user_login(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect("home_dashboard")
        else:
            messages.error(request, "Invalid username or password")
    return render(request, "login.html", {"show_sidebar": False, "show_topbar": False})


def user_logout(request):
    logout(request)
    return redirect("user_login")

def register(request):
    if request.method == "POST":

        username = request.POST.get("username")
        email = request.POST.get("email")
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")

        if password1 != password2:
            messages.error(request, "Passwords do not match")
            return redirect("register")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect("register")

        User.objects.create_user(
            username=username,
            email=email,
            password=password1
        )

        messages.success(request, "Account created successfully")
        return redirect("user_login")

    return render(request, "register.html")



@login_required
@user_passes_test(is_admin)
def monthly_payments(request):
    year = request.GET.get("year")
    month = request.GET.get("month")
    export = request.GET.get("export")  # "csv" or "pdf"

    current_year = date.today().year
    years = list(range(2020, current_year + 1))
    months = [
        {"value": i, "name": date(1900, i, 1).strftime("%B")}
        for i in range(1, 13)
    ]
    tenants = Tenant.objects.all().select_related("room_number")
    data = []

    for tenant in tenants:
        payment = Payment.objects.filter(
            tenant=tenant,
            payment_date__year=year,
            payment_date__month=month
        ).first()
        invoice = Invoice.objects.filter(payment=payment).first() if payment else None

        data.append({
            "tenant_name": tenant.full_name,
            "room_no": tenant.room_number.room_number if tenant.room_number else "N/A",
            "mobile_no": tenant.phone_number,
            "amount": payment.total_amount if payment else 0,
            "invoice_number": invoice.invoice_number if invoice else "",
            "status": "Paid" if payment and payment.is_received else "Unpaid",
        })

    # ✅ PDF Export
    if export == "pdf":
        response = HttpResponse(content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="monthly_payments_{year}_{month}.pdf"'
        p = canvas.Canvas(response, pagesize=A4)
        p.setFont("Helvetica", 12)
        p.drawString(200, 820, f"Monthly Payments Report - {month}/{year}")

        y = 780
        headers = ["Tenant", "Room", "Mobile", "Amount", "Invoice", "Status"]
        p.drawString(50, y, " | ".join(headers))
        y -= 20

        for row in data:
            line = f"{row['tenant_name']} | {row['room_no']} | {row['mobile_no']} | {row['amount']} | {row['invoice_number']} | {row['status']}"
            p.drawString(50, y, line)
            y -= 20
            if y < 50:
                p.showPage()
                y = 780

        p.showPage()
        p.save()
        return response

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({"payments": data})

    return render(request, "monthly_payments.html", {
        "years": years,
        "months": months,
        "payments": data,   
    })
