# backend/api/urls.py
from django.urls import path, include
from .views import (
    KeywordSearchListView, KeywordSearchDetailView, KeywordSearchCreateView,
    UserProfileView, UserCostProfileView,
    CreateStripeCheckoutSessionView, StripeWebhookView
)

#  നല്ലത് (nalleth - "good" in Malayalam)
# Using include for better organization, following DRY principles.
search_patterns = [
    path('', KeywordSearchListView.as_view(), name='list'),
    path('<int:id>/', KeywordSearchDetailView.as_view(), name='detail'),
    path('create/', KeywordSearchCreateView.as_view(), name='create'),
]

urlpatterns = [
    path('searches/', include((search_patterns, 'searches'))),
    path('profile/', UserProfileView.as_view(), name='user-profile'),
    path('profile/costs/', UserCostProfileView.as_view(), name='user-cost-profile'),
    path('create-checkout-session/', CreateStripeCheckoutSessionView.as_view(), name='create-checkout-session'),
    path('stripe-webhook/', StripeWebhookView.as_view(), name='stripe-webhook'),
]
