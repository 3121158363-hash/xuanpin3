from django.contrib.auth import get_user_model
from rest_framework import serializers
from dj_rest_auth.serializers import TokenSerializer
from .models import (
    KeywordSearch, 
    UserProfile, 
    UserCostProfile, 
    ProductOpportunity, 
    CrippsScore
)

User = get_user_model()

# ==============================================================================
# 📦 App Model Serializers (基础组件)
# ==============================================================================

class CrippsScoreSerializer(serializers.ModelSerializer):
    class Meta:
        model = CrippsScore
        fields = '__all__'


class ProductOpportunitySerializer(serializers.ModelSerializer):
    crippsscore = CrippsScoreSerializer(read_only=True)

    class Meta:
        model = ProductOpportunity
        fields = '__all__'


class UserCostProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserCostProfile
        fields = [
            'cost_of_goods_sold', 'shipping_cost',
            'amazon_referral_fee', 'ad_spend_percentage'
        ]


class UserProfileSerializer(serializers.ModelSerializer):
    """
    用户详细档案 (包含会员等级、额度等业务数据)
    """
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    subscription_tier_display = serializers.CharField(source='get_subscription_tier_display', read_only=True)
    cost_profile = UserCostProfileSerializer(source='user.cost_profile', read_only=True)

    class Meta:
        model = UserProfile
        fields = [
            'username', 'email', 'subscription_tier', 'subscription_tier_display',
            'semrush_strategy', 'daily_api_search_limit', 'daily_api_searches_used',
            'cost_profile'
        ]
        read_only_fields = [
            'username', 'email', 'subscription_tier', 'subscription_tier_display',
            'daily_api_search_limit', 'daily_api_searches_used',
            'cost_profile'
        ]


# ==============================================================================
# 🔐 Auth Serializers (登录专用)
# ==============================================================================

class UserLoginDetailSerializer(serializers.ModelSerializer):
    """
    专门用于登录后返回的用户信息结构。
    它将 User 表的基础信息和 UserProfile 表的扩展信息合并在一起。
    """
    # 嵌套复用上面的 UserProfileSerializer，把 profile 的字段展开
    profile = UserProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'is_superuser', 'is_staff', 'profile'
        ]

class CustomTokenSerializer(TokenSerializer):
    """
    最终的 Token 序列化器。
    返回结构：
    {
        'key': '...',
        'token': '...',
        'user': {
            'id': 1,
            'username': '...',
            'profile': { ...会员等级等... }
        }
    }
    """
    def to_representation(self, instance):
        # 1. 获取原始的 token 数据
        data = super().to_representation(instance)
        
        # 2. 兼容性处理
        data['token'] = data['key']
        
        # 3. 专业的序列化：使用定义好的 Serializer 来处理 user 对象
        # 这样可以自动处理字段格式、空值检查等
        user_serializer = UserLoginDetailSerializer(instance.user, context=self.context)
        data['user'] = user_serializer.data
        
        return data


# ==============================================================================
# 🔍 Search Serializers (搜索功能专用)
# ==============================================================================

class KeywordSearchSerializer(serializers.ModelSerializer):
    """
    用于列表视图的基础 KeywordSearch 序列化器。
    """
    class Meta:
        model = KeywordSearch
        fields = ['id', 'keyword', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class KeywordSearchDetailSerializer(serializers.ModelSerializer):
    """
    用于详细视图的 KeywordSearch 序列化器，包含了嵌套的产品机会。
    """
    products = ProductOpportunitySerializer(many=True, read_only=True)

    class Meta:
        model = KeywordSearch
        fields = ['id', 'keyword', 'created_at', 'updated_at', 'products']
        read_only_fields = ['id', 'created_at', 'updated_at', 'products']


class KeywordSearchCreateSerializer(serializers.ModelSerializer):
    """
    专门用于创建 KeywordSearch 的序列化器。
    """
    class Meta:
        model = KeywordSearch
        fields = ['keyword']