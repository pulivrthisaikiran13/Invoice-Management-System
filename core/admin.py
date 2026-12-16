from django.contrib import admin
from .models import Tenant, Room, Payment, Invoice

@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = (
        'full_name', 'email', 'phone_number',
        'aadhaar_number', 'joining_date',
        'monthly_rent', 'security_deposit',
        'status', 'room_number'
    )
    search_fields = ('full_name', 'email', 'phone_number', 'aadhaar_number')
    list_filter = ('status', 'joining_date', 'room_number')

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('room_number', 'number_of_beds', 'occupied_beds', 'status')
    search_fields = ('room_number',)
    list_filter = ('status',)

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        'tenant', 'get_room_number', 'rent', 'previous_due',
        'extra_charges', 'discount',
        'total_amount', 'payment_date',
        'payment_method', 'is_received'
    )

    def get_room_number(self, obj):
        if obj.tenant and obj.tenant.room_number:
            return obj.tenant.room_number.room_number
        return '-'
    get_room_number.short_description = 'Room No'

    search_fields = ('tenant__full_name', 'tenant__aadhaar_number')
    list_filter = ('payment_method', 'is_received', 'payment_date')

@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ('invoice_number', 'tenant', 'get_room_number', 'payment', 'pg_name', 'created_at')

    def get_room_number(self, obj):
        if obj.tenant and obj.tenant.room_number:
            return obj.tenant.room_number.room_number
        return '-'
    get_room_number.short_description = 'Room No'
    
    search_fields = ('invoice_number', 'tenant__full_name', 'pg_name')
    list_filter = ('created_at',)