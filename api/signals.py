import secrets
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Company
 
@receiver(post_save, sender=User)
def create_company_profile(sender, instance, created, **kwargs):
    # Check instance._state.adding to detect first-time creation
    is_adding = getattr(instance, '_state', None) and instance._state.adding
    if created or is_adding:
        Company.objects.create(
            user=instance,
            company_name=instance.email or instance.username,  # overwritten by view
            api_key=secrets.token_urlsafe(32)
        )
