# backend/api/urls.py
from django.urls import path
from .views import (
    KeywordSearchCreateView, UserProfileView,
    UserCostProfileView, KeywordSearchResultView,
    CreateStripeCheckoutSessionView, StripeWebhookView
)

urlpatterns = [
    path('search/', KeywordSearchCreateView.as_view(), name='keyword-search-create'),
    path('search/<int:keyword_search_id>/results/', KeywordSearchResultView.as_view(), name='keyword-search-result'),
    path('profile/', UserProfileView.as_view(), name='user-profile'),
    path('profile/costs/', UserCostProfileView.as_view(), name='user-cost-profile'),
    path('create-checkout-session/', CreateStripeCheckoutSessionView.as_view(), name='create-checkout-session'),
    path('stripe-webhook/', StripeWebhookView.as_view(), name='stripe-webhook'),
]
