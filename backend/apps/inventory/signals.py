from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.catalog.models import Product
from .models import InventoryBalance


@receiver(post_save, sender=Product)
def ensure_product_balance(sender, instance, created, **kwargs):
    if created and instance.tracks_stock:
        InventoryBalance.objects.get_or_create(tenant=instance.tenant, product=instance)
