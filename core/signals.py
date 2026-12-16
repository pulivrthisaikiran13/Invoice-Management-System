from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Tenant, Room, Payment, Invoice

@receiver(post_save, sender=Payment)
def create_invoice(sender, instance, created, **kwargs):
    if created and instance.is_received:
        if not Invoice.objects.filter(payment=instance).exists():
            Invoice.objects.create(
                tenant=instance.tenant,
                payment=instance,
                pg_name="Sunrise Corporate Men's PG",
            )

@receiver(post_save, sender=Tenant)
def update_room_on_tenant_add(sender, instance, **kwargs):
    room = instance.room_number
    room.occupied_beds = Tenant.objects.filter(room_number=room).count()
    room.save()

@receiver(post_delete, sender=Tenant)
def update_room_on_tenant_remove(sender, instance, **kwargs):
    room = instance.room_number
    room.occupied_beds = Tenant.objects.filter(room_number=room).count()
    room.save()

@receiver([post_save, post_delete], sender=Tenant)
def update_room_occupied_beds(sender, instance, **kwargs):
    room = instance.room_number
    room.occupied_beds = Tenant.objects.filter(room_number=room).count()
    room.status = "Full" if room.number_of_beds - room.occupied_beds == 0 else "Available"
    room.save(update_fields=["occupied_beds", "status"])
