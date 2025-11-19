# backend/api/clients.py
import os

import os
import io
import requests
import pandas as pd
from pytrends.request import TrendReq

class GoogleTrendsClient:
    """
    A client to interact with Google Trends using the pytrends library.
    """

    def get_reach_score(self, keyword: str) -> float:
        """
        Fetches the interest over time for a given keyword and calculates a
        normalized "reach score".

        The score is the average interest over the last 12 months.
        Pytrends returns a score from 0-100, so the average will also be in this range.

        Args:
            keyword: The search term to analyze.

        Returns:
            A score between 0 and 100 representing the average search interest.
            Returns 0.0 if there is an error or no data.
        """
        try:
            pytrends = TrendReq(hl='en-US', tz=360)
            pytrends.build_payload([keyword], cat=0, timeframe='today 12-m', geo='', gprop='')

            # Get interest over time data
            interest_df = pytrends.interest_over_time()

            if interest_df.empty:
                return 0.0

            # The dataframe contains the keyword as a column with scores from 0-100
            # We calculate the mean of this column to get an average score.
            # We drop the 'isPartial' column if it exists.
            if 'isPartial' in interest_df.columns:
                interest_df = interest_df.drop(columns=['isPartial'])

            if keyword in interest_df.columns:
                # Calculate the average interest
                average_score = interest_df[keyword].mean()
                return round(average_score, 2)
            else:
                return 0.0

        except Exception as e:
            # In a real application, you'd want to log this error
            print(f"An error occurred while fetching Google Trends data: {e}")
            return 0.0
            interest_df = pytrends.interest_over_time()

            if interest_df.empty or keyword not in interest_df.columns:
                return 0.0

            if 'isPartial' in interest_df.columns:
                interest_df = interest_df.drop(columns=['isPartial'])

            return round(interest_df[keyword].mean(), 2)
        except Exception as e:
            print(f"An error occurred while fetching Google Trends data: {e}")
            return 0.0


class AlibabaClient:
    """
    A client to interact with an Alibaba data provider (e.g., TMAPI).
    Follows the graceful fallback pattern: uses real API if a key is present,
    otherwise returns structured mock data.
    """

    def __init__(self):
        self.api_key = os.environ.get('TMAPI_API_KEY')
        self.base_url = "https://tmapi.com/api/alibaba/search" # Example URL

    def get_supply_chain_data(self, keyword: str) -> dict:
        """
        Fetches supply chain data for a given keyword.

        If TMAPI_API_KEY is set, this would make a real API call.
        For now, it returns high-quality mock data if the key is not found.

        Args:
            keyword: The product keyword to search for.

        Returns:
            A dictionary containing supply chain metrics.
        """
        if self.api_key:
            # In a real implementation, you would build the request and send it.
            # e.g., requests.get(self.base_url, params={'api_key': self.api_key, 'keyword': keyword})
            print(f"TMAPI_API_KEY is set. In a real app, an API call for '{keyword}' would be made here.")
            # For now, we'll still return mock data to not break the flow.
            # In a production scenario, this part would be replaced by the actual API response handling.
            return self._get_mock_data(keyword)
        else:
            print(f"TMAPI_API_KEY not found. Falling back to mock data for '{keyword}'.")
            return self._get_mock_data(keyword)

    def _get_mock_data(self, keyword: str) -> dict:
        """
        Generates structured mock data for the supply chain.
        This helps in developing and testing the S-Score calculation logic
        without needing a live API key.
        """
        # We can make the mock data slightly dynamic based on the keyword length
        # to simulate variability.
        hash_val = len(keyword) % 4

        if hash_val == 0: # Represents a well-established market
            return {
                'supplier_count': 250,
                'average_supplier_rating': 4.8,
                'average_moq': 50, # Minimum Order Quantity
                'logistics_score': 8.5, # On a scale of 1-10
            }
        elif hash_val == 1: # Represents a niche, new market
            return {
                'supplier_count': 45,
                'average_supplier_rating': 4.3,
                'average_moq': 500,
                'logistics_score': 6.0,
            }
        elif hash_val == 2: # Represents a competitive, saturated market
            return {
                'supplier_count': 1200,
                'average_supplier_rating': 4.5,
                'average_moq': 100,
                'logistics_score': 9.0,
            }
        else: # Represents a standard market
            return {
                'supplier_count': 150,
                'average_supplier_rating': 4.6,
                'average_moq': 200,
                'logistics_score': 7.5,
            }
        self.base_url = "https://tmapi.top/api/alibaba/search-items" # Corrected URL from docs

    def get_supply_chain_data(self, keyword: str) -> dict:
        """
        Fetches and processes supply chain data for a given keyword.
        """
        if not self.api_key:
            print(f"TMAPI_API_KEY not found. Falling back to mock data for '{keyword}'.")
            return self._get_mock_data(keyword)

        params = {
            'keywords': keyword,
            'is_verified_supplier': 'true', # Filter for verified suppliers
        }
        headers = {
            'Authorization': f"Bearer {self.api_key}"
        }

        try:
            response = requests.get(self.base_url, params=params, headers=headers, timeout=30)
            response.raise_for_status()  # Raise an exception for bad status codes (4xx or 5xx)
            return self._parse_response(response.json())
        except requests.exceptions.RequestException as e:
            print(f"An error occurred during TMAPI request for '{keyword}': {e}")
            # Fallback to mock data on API failure to ensure service continuity
            return self._get_mock_data(keyword)

    def _parse_response(self, response_json: dict) -> dict:
        """
        Parses the JSON response from the TMAPI API based on our assumed structure.
        """
        # ASSUMPTION: The field names are 'total_results', 'items', 'moq', and 'supplier'.'rating'.
        # These may need to be adjusted when a real API response is available.
        supplier_count = response_json.get('total_results', 0)
        items = response_json.get('items', [])

        if not items:
            return {
                'supplier_count': supplier_count,
                'average_supplier_rating': 0,
                'average_moq': 0,
            }

        total_rating = 0
        total_moq = 0
        valid_items_for_rating = 0
        valid_items_for_moq = 0

        for item in items:
            supplier = item.get('supplier')
            if supplier and 'rating' in supplier:
                total_rating += float(supplier['rating'])
                valid_items_for_rating += 1

            if 'moq' in item:
                total_moq += int(item['moq'])
                valid_items_for_moq += 1

        average_rating = (total_rating / valid_items_for_rating) if valid_items_for_rating > 0 else 0
        average_moq = (total_moq / valid_items_for_moq) if valid_items_for_moq > 0 else 0

        return {
            'supplier_count': supplier_count,
            'average_supplier_rating': round(average_rating, 2),
            'average_moq': round(average_moq, 2),
        }

    def _get_mock_data(self, keyword: str) -> dict:
        """
        Generates structured mock data for the supply chain.
        """
        hash_val = len(keyword) % 4
        if hash_val == 0:
            return {'supplier_count': 250, 'average_supplier_rating': 4.8, 'average_moq': 50}
        elif hash_val == 1:
            return {'supplier_count': 45, 'average_supplier_rating': 4.3, 'average_moq': 500}
        elif hash_val == 2:
            return {'supplier_count': 1200, 'average_supplier_rating': 4.5, 'average_moq': 100}
        else:
            return {'supplier_count': 150, 'average_supplier_rating': 4.6, 'average_moq': 200}


import redis
import json

class SemrushClient:
    """
    A client to interact with the Semrush API.
    Handles CSV responses and gracefully falls back to mock data if no API key is present.
    """

    def __init__(self):
        self.api_key = os.environ.get('SEMRUSH_API_KEY')
        self.base_url = "https://api.semrush.com/"

    def get_competition_data(self, keyword: str, database: str = 'us') -> dict:
        """
        Fetches competition data for a given keyword from the Semrush Keyword Overview API.
        """
        if not self.api_key:
            print(f"SEMRUSH_API_KEY not found. Falling back to mock data for '{keyword}'.")
        try:
            self.redis_client = redis.StrictRedis(host='localhost', port=6379, db=0, decode_responses=True)
            self.redis_client.ping()
            print("Successfully connected to Redis.")
        except redis.exceptions.ConnectionError as e:
            print(f"Could not connect to Redis: {e}. Caching will be disabled.")
            self.redis_client = None

    def get_competition_data(self, keyword: str, database: str = 'us', strategy: str = 'detailed') -> dict:
        """
        Fetches competition data for a given keyword using the specified strategy.
        """
        if strategy == 'broad':
            return self._get_broad_analysis(keyword, database)

        # Default to 'detailed' strategy
        return self._get_detailed_analysis(keyword, database)

    def _get_detailed_analysis(self, keyword: str, database: str = 'us') -> dict:
        """
        Performs a detailed analysis of a single keyword using the 'phrase_overview' endpoint.
        """
        cache_key = f"semrush:detailed:{database}:{keyword}"
        if self.redis_client:
            try:
                cached_data = self.redis_client.get(cache_key)
                if cached_data:
                    print(f"Cache hit for detailed analysis of '{keyword}'.")
                    return json.loads(cached_data)
            except redis.exceptions.RedisError as e:
                print(f"Redis error while getting cache for '{keyword}': {e}")

        if not self.api_key:
            print("SEMRUSH_API_KEY not found. Falling back to mock data.")
            return self._get_mock_data(keyword)

        params = {
            'type': 'phrase_overview',
            'key': self.api_key,
            'phrase': keyword,
            'database': database,
            'export_columns': 'Ph,Kd,Cp,Nq', # Phrase, Keyword Difficulty, CPC, Search Volume
            'export_columns': 'Ph,Kd,Cp,Nq',
        }

        try:
            response = requests.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            return self._parse_csv_response(response.text)
        except requests.exceptions.RequestException as e:
            print(f"An error occurred during Semrush request for '{keyword}': {e}")
            return self._get_mock_data(keyword)

            data = self._parse_csv_response(response.text)

            if data and self.redis_client:
                try:
                    self.redis_client.setex(cache_key, 259200, json.dumps(data))
                except redis.exceptions.RedisError as e:
                    print(f"Redis error while setting cache for '{keyword}': {e}")

            return data
        except requests.exceptions.RequestException as e:
            print(f"An error during Semrush detailed request for '{keyword}': {e}")
            return {} # Return empty dict on failure now

    def _get_broad_analysis(self, keyword: str, database: str = 'us') -> dict:
        """
        Performs a broad analysis of related keywords using the 'phrase_related' endpoint.
        This provides a market-level view of competition.
        """
        cache_key = f"semrush:broad:{database}:{keyword}"
        if self.redis_client:
            try:
                cached_data = self.redis_client.get(cache_key)
                if cached_data:
                    print(f"Cache hit for broad analysis of '{keyword}'.")
                    return json.loads(cached_data)
            except redis.exceptions.RedisError as e:
                print(f"Redis error while getting cache for '{keyword}': {e}")

        if not self.api_key:
            print("SEMRUSH_API_KEY not found. Falling back to mock data.")
            return self._get_mock_data(keyword)

        params = {
            'type': 'phrase_related',
            'key': self.api_key,
            'phrase': keyword,
            'database': database,
            'export_columns': 'Ph,Kd,Cp,Nq',
            'display_limit': '10', # Get top 10 related keywords
        }

        try:
            response = requests.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            data = self._parse_and_aggregate_related(response.text)

            if data and self.redis_client:
                try:
                    self.redis_client.setex(cache_key, 259200, json.dumps(data))
                except redis.exceptions.RedisError as e:
                    print(f"Redis error while setting cache for '{keyword}': {e}")

            return data
        except requests.exceptions.RequestException as e:
            print(f"An error during Semrush broad request for '{keyword}': {e}")
            return {} # Return empty dict on failure now

    def _parse_and_aggregate_related(self, csv_data: str) -> dict:
        """
        Parses the CSV from the 'phrase_related' endpoint and aggregates the results.
        """
        try:
            df = pd.read_csv(io.StringIO(csv_data), sep=';')
            if df.empty:
                return {}

            # Convert columns to numeric, coercing errors
            df['Keyword Difficulty'] = pd.to_numeric(df['Keyword Difficulty'], errors='coerce')
            df['CPC'] = pd.to_numeric(df['CPC'], errors='coerce')
            df['Search Volume'] = pd.to_numeric(df['Search Volume'], errors='coerce')

            # Drop rows with NaN values that resulted from coercion
            df.dropna(subset=['Keyword Difficulty', 'CPC', 'Search Volume'], inplace=True)

            if df.empty:
                return {}

            return {
                'keyword_difficulty': round(df['Keyword Difficulty'].mean(), 2),
                'cpc': round(df['CPC'].mean(), 2),
                'search_volume': int(df['Search Volume'].sum()), # Sum of volume for market size
            }
        except Exception as e:
            print(f"Error parsing or aggregating Semrush related keywords CSV: {e}")
            return {}

    def _parse_csv_response(self, csv_data: str) -> dict:
        """
        Parses a CSV string response from the Semrush API into a structured dictionary.
        """
        try:
            df = pd.read_csv(io.StringIO(csv_data), sep=';')
            if df.empty:
                return {}

            data = df.iloc[0]
            return {
                'keyword': data['Phrase'],
                'keyword_difficulty': float(data['Keyword Difficulty']),
                'cpc': float(data['CPC']),
                'search_volume': int(data['Search Volume']),
            }
        except (KeyError, IndexError, ValueError) as e:
            print(f"Error parsing Semrush CSV response: {e}")
            return {}

    def _get_mock_data(self, keyword: str) -> dict:
        """
        Generates structured mock data for Semrush competition metrics.
        """
        hash_val = len(keyword) % 3
        if hash_val == 0: # Low competition
            return {
                'keyword': keyword,
                'keyword_difficulty': 25.5,
                'cpc': 0.75,
                'search_volume': 12000,
            }
        elif hash_val == 1: # High competition
            return {
                'keyword': keyword,
                'keyword_difficulty': 88.2,
                'cpc': 3.50,
                'search_volume': 250000,
            }
        else: # Medium competition
            return {
                'keyword': keyword,
                'keyword_difficulty': 60.1,
                'cpc': 1.80,
                'search_volume': 85000,
            }

class AmazonClient:
    """
    A client to interact with Amazon data via a third-party scraper API (ScraperAPI).
    This client is responsible for fetching product reviews to calculate the I-Score.
    """
    def __init__(self):
        self.api_key = os.environ.get('SCRAPERAPI_API_KEY')
        self.base_url = "http://api.scraperapi.com"

    def get_impact_data(self, keyword: str) -> dict:
        """
        Fetches Amazon product reviews for a given keyword and analyzes them
        to identify pain points and feature requests.
        """
        if not self.api_key:
            print(f"SCRAPERAPI_API_KEY not found. Falling back to mock data for '{keyword}'.")
            return self._get_mock_data(keyword)

        # This is a simplified two-step process:
        # 1. Search for products by keyword to get a list of ASINs.
        # 2. For the top product, fetch its reviews.

        # In a real implementation, we would need to implement this logic.
        # For now, we will assume we have the ASIN of the top product.
        # This will be a placeholder until the full implementation.
        asin = "B07YF2KA6Y" # A placeholder ASIN for a sample product

        params = {
            'api_key': self.api_key,
            'url': f'https://www.amazon.com/product-reviews/{asin}/'
        }

        try:
            response = requests.get(self.base_url, params=params, timeout=60)
            response.raise_for_status()
            reviews = response.json().get('reviews', [])
            return self._analyze_reviews(reviews)
        except requests.exceptions.RequestException as e:
            print(f"An error occurred during ScraperAPI request for '{keyword}': {e}")
            return self._get_mock_data(keyword)

    def _analyze_reviews(self, reviews: list) -> dict:
        """
        Analyzes a list of reviews to calculate a pain point index.
        This is a placeholder for a more sophisticated sentiment analysis implementation.
        """
        if not reviews:
            return {'pain_point_index': 0, 'total_reviews': 0}

        # Simple analysis: count negative reviews (1 or 2 stars) as "pain points"
        pain_points = sum(1 for review in reviews if review.get('rating', 5) <= 2)

        # Normalize the pain point index to a scale of 0-100
        pain_point_index = (pain_points / len(reviews)) * 100 if reviews else 0

        return {
            'pain_point_index': round(pain_point_index, 2),
            'total_reviews': len(reviews),
        }

    def _get_mock_data(self, keyword: str) -> dict:
        """
        Generates structured mock data for the Impact Score analysis.
        """
        hash_val = len(keyword) % 3
        if hash_val == 0: # High impact / many pain points
            return {'pain_point_index': 85.0, 'total_reviews': 250}
        elif hash_val == 1: # Low impact / few pain points
            return {'pain_point_index': 20.0, 'total_reviews': 120}
        else: # Medium impact
            return {'pain_point_index': 50.0, 'total_reviews': 500}


class TikTokClient:
    """
    A client to interact with TikTok data via a third-party scraper API (Apify).
    This client is responsible for fetching trend data to enhance the R-Score.
    """
    def __init__(self):
        self.api_key = os.environ.get('APIFY_API_KEY')

    def get_trend_score(self, keyword: str) -> float:
        """
        Fetches TikTok trend data for a given keyword and calculates a trend score.
        """
        if not self.api_key:
            print(f"APIFY_API_KEY not found. Falling back to mock data for '{keyword}'.")
            return self._get_mock_data(keyword)

        # This is a placeholder for the actual Apify API call.
        # In a real implementation, we would use the apify-client library
        # to call the "thuannguyenit/tiktok-trending-scraper" actor.
        # For now, we will simulate the result of such a call.

        # Placeholder logic: parse the scraped data and calculate a score.
        # For example, we could count the number of trending videos that
        # mention the keyword in their description or hashtags.

        # Simulate a successful API call with some data.
        trending_videos = [
            {"desc": f"Check out this cool new {keyword} product!"},
            {"desc": "Another video"},
            {"desc": f"I love my new {keyword}!"},
        ]

        return self._calculate_trend_score(trending_videos, keyword)

    def _calculate_trend_score(self, videos: list, keyword: str) -> float:
        """
        Analyzes a list of trending videos to calculate a trend score.
        """
        if not videos:
            return 0.0

        mentions = sum(1 for video in videos if keyword.lower() in video.get('desc', '').lower())

        # Normalize the score. Let's say 5 or more mentions is a perfect score.
        trend_score = min((mentions / 5) * 100, 100)

        return round(trend_score, 2)

    def _get_mock_data(self, keyword: str) -> float:
        """
        Generates a mock trend score.
        """
        hash_val = len(keyword) % 3
        if hash_val == 0: # High trend
            return 95.0
        elif hash_val == 1: # Low trend
            return 15.0
        else: # Medium trend
            return 60.0
