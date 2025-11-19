# backend/api/tasks.py
from celery import shared_task
from django.contrib.auth.models import User
from .services import CrippsScoreService, get_mock_product_data
from .models import KeywordSearch, ProductOpportunity, CrippsScore, UserProfile
from .clients import (
    GoogleTrendsClient,
    AlibabaClient,
    SemrushClient,
    AmazonClient,
    TikTokClient
)

@shared_task
def analyze_keyword_and_create_product(keyword, search_id, user_id, semrush_strategy='detailed'):
    """
    A background task to analyze a keyword, find a product opportunity,
    and calculate its C-R-I-P-S score by fetching data from various real APIs.
    """
    print(f"Starting analysis for keyword: {keyword} (Search ID: {search_id}, User ID: {user_id}, Strategy: {semrush_strategy})")

    # Get the search instance and user
    try:
        search_instance = KeywordSearch.objects.get(id=search_id)
        user = User.objects.get(id=user_id)
    except (KeywordSearch.DoesNotExist, User.DoesNotExist):
        print(f"Could not find Search ID {search_id} or User ID {user_id}. Aborting task.")
        return

    # Initialize clients
    trends_client = GoogleTrendsClient()
    tiktok_client = TikTokClient()
    alibaba_client = AlibabaClient()
    semrush_client = SemrushClient()
    amazon_client = AmazonClient()

    # 1. Get Google Trends data (for R-Score)
    google_trends_score = trends_client.get_reach_score(keyword)
    print(f"Retrieved Google Trends Score: {google_trends_score}")

    # 2. Get TikTok trend data (for R-Score)
    tiktok_trend_score = tiktok_client.get_trend_score(keyword)
    print(f"Retrieved TikTok Trend Score: {tiktok_trend_score}")

    # 3. Get Alibaba data (for S-Score)
    supply_chain_data = alibaba_client.get_supply_chain_data(keyword)
    print(f"Retrieved Supply Chain data: {supply_chain_data}")

    # 4. Get Semrush data (for C-Score)
    competition_data = semrush_client.get_competition_data(keyword, strategy=semrush_strategy)
    print(f"Retrieved Competition data: {competition_data}")

    # 5. Get Amazon data (for I-Score)
    impact_data = amazon_client.get_impact_data(keyword)
    print(f"Retrieved Impact data: {impact_data}")

    # 6. Consolidate all data sources (start with mock data as a base)
    product_data = get_mock_product_data()
    product_data['reach_score'] = google_trends_score
    product_data['tiktok_trend_score'] = tiktok_trend_score
    product_data['supply_chain_data'] = supply_chain_data
    product_data['competition_data'] = competition_data
    product_data['impact_data'] = impact_data

    # 7. Create a product opportunity entry
    product = ProductOpportunity.objects.create(
        keyword_search=search_instance,
        product_name=f"Product Opportunity for '{keyword}'",
        product_url="http://example.com/product" # Placeholder URL
    )

    # Handle no data scenario from Semrush for user feedback
    if not competition_data:
        product.notes = "No specific competition data was found for this keyword. The C-Score is neutral. Consider a broader search term for more accurate results."
        product.save()
        print(f"No Semrush data for '{keyword}'. A neutral C-Score will be used.")

    # 8. Calculate the final score using the service, passing in the user's cost profile
    service = CrippsScoreService(product_data, user_cost_profile=user.cost_profile)
    scores = service.calculate_score()

    # 9. Save the final calculated scores to the database
    CrippsScore.objects.create(
        product=product,
        c_score=scores['c_score'],
        r_score=scores['r_score'],
        i_score=scores['i_score'],
        p_score=scores['p_score'],
        s_score=scores['s_score'],
        final_score=scores['final_score']
    )

    print(f"Successfully analyzed keyword '{keyword}' and created product score.")
    return f"Analysis complete for {keyword}"


@shared_task
def reset_daily_api_searches():
    """
    A daily task to reset the `daily_api_searches_used` counter for all users.
    """
    print("Starting daily task: Resetting API search counts.")
    updated_count = UserProfile.objects.update(daily_api_searches_used=0)
    print(f"Successfully reset API search counts for {updated_count} user(s).")
    return f"Reset complete for {updated_count} users."
