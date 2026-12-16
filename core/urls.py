from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TenantViewSet, RoomViewSet, PaymentViewSet, InvoiceViewSet
from .import views
from django.contrib.auth import views as auth_views
from django.contrib import admin

router = DefaultRouter()
router.register(r'tenants', TenantViewSet)
router.register(r'rooms', RoomViewSet)
router.register(r'payments', PaymentViewSet)
router.register(r'invoices', InvoiceViewSet)

urlpatterns = [
    path('api/', include(router.urls)),
    path("admin/", admin.site.urls),
    #<------------------ Tenants -------------------->
    path('tenants/', views.tenant_list, name='tenant_list'),
    path('tenants/add/', views.tenant_add, name='tenant_add'),
    path('tenants/update/<int:tenant_id>/', views.tenant_update, name='tenant_update'),
    path('tenants/delete/<int:tenant_id>/', views.tenant_delete, name='tenant_delete'),

    #<------------------- Rooms --------------------->
    path('rooms/', views.room_list, name='room_list'),
    path('rooms/add/', views.room_add, name='room_add'),
    path('rooms/update/<int:room_id>/', views.room_update, name='room_update'),
    path('rooms/delete/<int:room_id>/', views.room_delete, name='room_delete'),

    #<------------------- Payments ------------------->
    path('payments/', views.payment_list, name='payment_list'),
    path('payments/add/', views.payment_add, name='payment_add'),
    path("payments/update/<int:id>/", views.payment_update, name="payment_update"),
    path('payments/delete/<int:payment_id>/', views.payment_delete, name='payment_delete'),

    #<------------------- Invoice ---------------------->
    path('invoices/', views.invoice_list, name='invoice_list'),
    path('invoices/add/', views.invoice_add, name='invoice_add'),
    path('invoices/update/<int:invoice_id>/', views.invoice_update, name='invoice_update'),
    path('invoices/delete/<int:invoice_id>/', views.invoice_delete, name='invoice_delete'),


    # Custom actions
    path('invoices/<int:pk>/download/', InvoiceViewSet.as_view({'get': 'download_pdf'}), name='invoice-download-pdf'),
    path('invoices/<int:pk>/email/', InvoiceViewSet.as_view({'post': 'email_invoice'}), name='invoice-email-invoice'),
    path('invoices/<int:pk>/whatsapp/', InvoiceViewSet.as_view({'post': 'whatsapp_invoice'}), name='invoice-whatsapp-invoice'),

    #<------------------- Login & Analysis ----------------------->
    path('', views.user_login, name='user_login'),
    path("register/", views.register, name="register"),
    path("login/", views.user_login, name="user_login"),
    path("logout/", views.user_logout, name="user_logout"),
    path("", views.home_dashboard, name="home_dashboard"),
    path("home/", views.home_dashboard, name="home_dashboard"),
    path("analysis/", views.payment_analysis, name="payment_analysis"),
    path("export-payments-excel/", views.export_payments_excel, name="export_payments_excel"),


    #<--------------------- Forgot Password ------------------------>
    path(
        "forgot-password/",
        auth_views.PasswordResetView.as_view(
            template_name="forgot_password.html"
        ),
        name="password_reset"
    ),

    path(
        "forgot-password-sent/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="forgot_password_sent.html"
        ),
        name="password_reset_done"
    ),

    path(
        "reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="reset_password.html"
        ),
        name="password_reset_confirm"
    ),

    path(
        "reset-complete/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="reset_password_complete.html"
        ),
        name="password_reset_complete"
    ),
    #<-------------------- Month Report ---------------------------->

    path("monthly-payments/", views.monthly_payments, name="monthly_payments"),


]
