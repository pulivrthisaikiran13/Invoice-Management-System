from django.db import models
from .services.invoice_generator import generate_invoice
from django.utils.timezone import now
from django.core.exceptions import ValidationError


class Tenant(models.Model):
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone_number = models.CharField(max_length=15)

    aadhaar_number = models.CharField(max_length=20, unique=True, blank=True, null=True)
    emergency_contact = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)

    joining_date = models.DateField(blank=True, null=True)
    monthly_rent = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    security_deposit = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    due_date = models.DateField(blank=True, null=True)

    status = models.CharField(
        max_length=10,
        choices=[('Active', 'Active'), ('Inactive', 'Inactive')],
        default='Active'
    )

    room_number = models.ForeignKey('Room', on_delete=models.CASCADE, to_field='room_number')

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # update occupied_beds count for this room
        self.room_number.occupied_beds = Tenant.objects.filter(room_number=self.room_number).count()
        self.room_number.save()

    def clean(self):
        if self.room_number.remaining_beds <= 0:
            raise ValidationError(f"Room {self.room_number.room_number} is already full.")

    def __str__(self):
        return self.full_name


class Room(models.Model):
    room_number = models.CharField(max_length=10, unique=True)
    number_of_beds = models.IntegerField()
    occupied_beds = models.IntegerField(default=0)
    status = models.CharField(max_length=20, choices=[('Available','Available'),('Full','Full')])

    @property
    def remaining_beds(self):
        return max(self.number_of_beds - self.occupied_beds, 0)

    def save(self, *args, **kwargs):
    # Ensure numeric conversion
        self.number_of_beds = int(self.number_of_beds or 0)

        # First save the room so it has a valid ID
        super().save(*args, **kwargs)

        # Now you can safely query tenants linked to this room
        self.occupied_beds = Tenant.objects.filter(room_number=self).count()

        # Recalculate remaining beds
        remaining = max(self.number_of_beds - self.occupied_beds, 0)

        # Update status automatically
        self.status = "Full" if remaining == 0 else "Available"

        # Save again with updated fields
        super().save(update_fields=["occupied_beds", "status"])



    def __str__(self):
        return f"Room {self.room_number}"



class Payment(models.Model):

    STATUS_CHOICES = [
        ("Paid", "Paid"),
        ("Not Paid", "Not Paid"),
    ]

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='payments')
    rent = models.DecimalField(max_digits=10, decimal_places=2)
    previous_due = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    extra_charges = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateField()
    payment_method = models.CharField(
        max_length=50,
        choices=[('Cash', 'Cash'), ('Online', 'Online'), ('UPI', 'UPI')]
    )
    is_received = models.BooleanField(default=False)

    def __str__(self):
        return f"Payment by {self.tenant.full_name} on {self.payment_date}"



class Invoice(models.Model):
    invoice_number = models.CharField(max_length=20, unique=True, blank=True)
    tenant = models.ForeignKey("Tenant", on_delete=models.CASCADE)
    payment = models.ForeignKey("Payment", on_delete=models.CASCADE)
    pg_name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    # 🔑 This field stores the generated PDF file
    pdf_file = models.FileField(upload_to="invoices/", blank=True, null=True)

    def save(self, *args, **kwargs):
        # Auto-generate invoice number
        if not self.invoice_number:
            year = now().year
            count = Invoice.objects.filter(created_at__year=year).count() + 1
            self.invoice_number = f"INV-{year}-{count:03d}"

        super().save(*args, **kwargs)

        # Auto-generate PDF after saving
        if not self.pdf_file:
            file_path = generate_invoice(self, self.tenant, self.payment)
            self.pdf_file.name = file_path
            super().save(update_fields=["pdf_file"])

    def __str__(self):
        return self.invoice_number


