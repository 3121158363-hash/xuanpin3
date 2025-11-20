from django.db import models
from django.contrib.auth.models import User

# Tier choices for user subscriptions
SUBSCRIPTION_TIERS = [
    ('free', 'Free'),
    ('pro', 'Pro'),
    ('premium', 'Premium'),
]

# Strategy choices for Semrush API
SEMRUSH_STRATEGIES = [
    ('detailed', 'Detailed'),
    ('broad', 'Broad'),
]

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    subscription_tier = models.CharField(
        max_length=10,
        choices=SUBSCRIPTION_TIERS,
        default='free'
    )
    semrush_strategy = models.CharField(
        max_length=10,
        choices=SEMRUSH_STRATEGIES,
        default='detailed'
    )
    daily_api_search_limit = models.IntegerField(default=5) # Default for free tier
    daily_api_searches_used = models.IntegerField(default=0)


    def __str__(self):
        return f"{self.user.username}'s Profile - {self.get_subscription_tier_display()}"


class UserCostProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cost_profile')
    cost_of_goods_sold = models.FloatField(default=10.0) # Default COGS in USD
    shipping_cost = models.FloatField(default=5.0) # Default shipping in USD
    amazon_referral_fee = models.FloatField(default=0.15) # Default 15% referral fee
    ad_spend_percentage = models.FloatField(default=0.1) # Default 10% of revenue for ads

    def __str__(self):
        return f"Cost Profile for {self.user.username}"


class KeywordSearch(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='keyword_searches')
    keyword = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.keyword

class ProductOpportunity(models.Model):
    keyword_search = models.ForeignKey(KeywordSearch, related_name='products', on_delete=models.CASCADE)
    product_name = models.CharField(max_length=255)
    product_url = models.URLField()
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.product_name

class CrippsScore(models.Model):
    product = models.OneToOneField(ProductOpportunity, on_delete=models.CASCADE, primary_key=True)
    c_score = models.FloatField()
    r_score = models.FloatField()
    i_score = models.FloatField()
    p_score = models.FloatField()
    s_score = models.FloatField()
    final_score = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.product.product_name} - {self.final_score}"
