# backend/api/signals.py
from django.db.models.signals import post_save
from django.contrib.auth.models import User
from django.dispatch import receiver
from .models import UserProfile, UserCostProfile

# A mapping of subscription tiers to their daily API search limits
TIER_LIMITS = {
    'free': 5,
    'pro': 100,
    'premium': 500,
}

@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    """
    Signal handler to create or update a UserProfile and UserCostProfile
    automatically when a User object is saved.

    Uses get_or_create to prevent race conditions and errors during user creation,
    especially for commands like createsuperuser where the user model
    might be saved multiple times.
    """
    # Use get_or_create to safely create the profile only if it doesn't exist.
    # This is idempotent and prevents the IntegrityError.
    profile, profile_created = UserProfile.objects.get_or_create(user=instance)
    UserCostProfile.objects.get_or_create(user=instance)

    # We only need to set the initial limit on the very first creation of the profile.
    if profile_created:
        profile.daily_api_search_limit = TIER_LIMITS.get(profile.subscription_tier, 5)
        profile.save()


@receiver(post_save, sender=UserProfile)
def update_api_limit_on_tier_change(sender, instance, **kwargs):
    """
    Update the user's daily API search limit when their subscription tier changes.
    """
    new_limit = TIER_LIMITS.get(instance.subscription_tier, 5)
    # Avoid recursion by checking if the limit is already correct before saving
    if instance.daily_api_search_limit != new_limit:
        instance.daily_api_search_limit = new_limit
        instance.save()
