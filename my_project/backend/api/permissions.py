# backend/api/permissions.py
from rest_framework.permissions import BasePermission

class IsProOrPremiumUser(BasePermission):
    """
    Custom permission to only allow users with a 'pro' or 'premium'
    subscription tier to access an endpoint.
    """
    message = "This feature is only available to Pro and Premium subscribers."

    def has_permission(self, request, view):
        # Check if the user is authenticated and has a profile
        if not request.user or not hasattr(request.user, 'profile'):
            return False

        # Check if the user's subscription tier is 'pro' or 'premium'
        return request.user.profile.subscription_tier in ['pro', 'premium']
