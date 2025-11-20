# backend/api/views.py
import stripe
from django.conf import settings
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from .models import KeywordSearch, UserProfile, UserCostProfile, ProductOpportunity
from .serializers import (
    KeywordSearchSerializer, KeywordSearchDetailSerializer, KeywordSearchCreateSerializer,
    UserProfileSerializer, UserCostProfileSerializer, ProductOpportunitySerializer
)
from django.db import transaction
from .tasks import analyze_keyword_and_create_product
from .permissions import IsProOrPremiumUser
from django.contrib.auth.models import User

stripe.api_key = settings.STRIPE_SECRET_KEY

# ==============================================================================
# 🔍 Keyword Search Views
# ==============================================================================

class KeywordSearchListView(generics.ListAPIView):
    """
    列出所有由当前用户发起的关键词搜索。
    """
    serializer_class = KeywordSearchSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # 确保只返回当前用户的搜索记录
        return KeywordSearch.objects.filter(user=self.request.user).order_by('-created_at')


class KeywordSearchDetailView(generics.RetrieveAPIView):
    """
    获取单个关键词搜索的详细信息，包含嵌套的产品机会。
    """
    serializer_class = KeywordSearchDetailSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = 'id'  # 或者 'pk'

    def get_queryset(self):
        # 确保用户只能访问自己的搜索记录
        return KeywordSearch.objects.filter(user=self.request.user)


class KeywordSearchCreateView(generics.CreateAPIView):
    """
    创建一个新的 KeywordSearch 并触发分析任务。
    需要 Pro 或 Premium 订阅。
    """
    serializer_class = KeywordSearchCreateSerializer
    permission_classes = [IsAuthenticated, IsProOrPremiumUser]

    def create(self, request, *args, **kwargs):
        user_profile = request.user.profile

        if user_profile.daily_api_searches_used >= user_profile.daily_api_search_limit:
            return Response(
                {"detail": "You have exceeded your daily API search limit."},
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        instance = self.perform_create(serializer)

        user_profile.daily_api_searches_used += 1
        user_profile.save()

        # 返回详细的序列化器数据
        response_serializer = KeywordSearchDetailSerializer(instance)
        headers = self.get_success_headers(response_serializer.data)

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED,
            headers=headers
        )

    def perform_create(self, serializer):
        instance = serializer.save(user=self.request.user)
        user_profile = self.request.user.profile
        analyze_keyword_and_create_product.delay(
            keyword=instance.keyword,
            search_id=instance.id,
            user_id=self.request.user.id,
            semrush_strategy=user_profile.semrush_strategy
        )
        return instance


class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    API view to retrieve or update the profile of the currently authenticated user.
    """
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        """
        Overrides the default get_object to return the profile
        of the currently authenticated user.
        """
        return self.request.user.profile


class UserCostProfileView(generics.RetrieveUpdateAPIView):
    """
    API view to retrieve or update the cost profile of the currently authenticated user.
    """
    queryset = UserCostProfile.objects.all()
    serializer_class = UserCostProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        """
        Overrides the default get_object to return the cost profile
        of the currently authenticated user.
        """
        return self.request.user.cost_profile


class KeywordSearchResultView(generics.RetrieveAPIView):
    """
    API view to retrieve the results of a keyword search.
    """
    queryset = ProductOpportunity.objects.all()
    serializer_class = ProductOpportunitySerializer
    permission_classes = [IsAuthenticated]
    lookup_field = 'keyword_search_id'


class CreateStripeCheckoutSessionView(APIView):
    """
    API view to create a new Stripe Checkout session for subscription upgrades.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        price_id = request.data.get('price_id')
        if not price_id:
            return Response({"error": "Price ID is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            checkout_session = stripe.checkout.Session.create(
                line_items=[
                    {
                        'price': price_id,
                        'quantity': 1,
                    },
                ],
                mode='subscription',
                success_url=request.build_absolute_uri('/') + '?success=true', # Placeholder URL
                cancel_url=request.build_absolute_uri('/') + '?canceled=true', # Placeholder URL
                customer_email=request.user.email,
                metadata={
                    'user_id': request.user.id
                }
            )
            return Response({'sessionId': checkout_session.id})
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class StripeWebhookView(APIView):
    """
    API view to handle Stripe webhooks.
    """
    def post(self, request, *args, **kwargs):
        payload = request.body
        sig_header = request.META['HTTP_STRIPE_SIGNATURE']
        event = None

        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
            )
        except ValueError as e:
            # Invalid payload
            return Response(status=status.HTTP_400_BAD_REQUEST)
        except stripe.error.SignatureVerificationError as e:
            # Invalid signature
            return Response(status=status.HTTP_400_BAD_REQUEST)

        # Handle the checkout.session.completed event
        if event['type'] == 'checkout.session.completed':
            session = event['data']['object']
            user_id = session['metadata'].get('user_id')

            try:
                user = User.objects.get(id=user_id)

                # Logic to determine the new subscription tier based on the price ID
                line_items = session.get('line_items', {}).get('data', [])
                if line_items:
                    price_id = line_items[0].get('price', {}).get('id')

                    if price_id == settings.STRIPE_PRO_PRICE_ID:
                        user.profile.subscription_tier = 'pro'
                    elif price_id == settings.STRIPE_PREMIUM_PRICE_ID:
                        user.profile.subscription_tier = 'premium'

                    user.profile.save()

            except User.DoesNotExist:
                return Response(status=status.HTTP_404_NOT_FOUND)

        return Response(status=status.HTTP_200_OK)
