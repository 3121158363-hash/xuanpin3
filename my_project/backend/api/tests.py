# backend/api/tests.py
from django.test import TestCase
from django.contrib.auth.models import User
from unittest.mock import patch, MagicMock
from rest_framework.test import APIClient
from rest_framework import status
from rest_framework.authtoken.models import Token
from io import StringIO
import requests
from django.core.management import call_command

from .models import KeywordSearch, UserProfile, ProductOpportunity, CrippsScore
from .services import CrippsScoreService, get_mock_product_data
from .clients import AlibabaClient, SemrushClient, AmazonClient, TikTokClient

class ClientsTest(TestCase):
    """
    Tests for the third-party API clients.
    """
    @patch('os.environ.get')
    def test_alibaba_client_no_api_key(self, mock_env_get):
        """
        Test that AlibabaClient returns mock data when TMAPI_API_KEY is not set.
        """
        mock_env_get.return_value = None
        client = AlibabaClient()
        data = client.get_supply_chain_data("test")

        self.assertEqual(client.api_key, None)
        self.assertIn('supplier_count', data)
        self.assertIn('average_supplier_rating', data)

    @patch('requests.get')
    @patch('os.environ.get')
    def test_alibaba_client_parses_response_correctly(self, mock_env_get, mock_requests_get):
        """
        Test that the client correctly parses a mocked successful API response.
        """
        mock_env_get.return_value = "test_key_123"
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "total_results": 1500,
            "items": [
                {"moq": 100, "supplier": {"rating": 4.8}},
                {"moq": 50, "supplier": {"rating": 4.6}},
                {"moq": 200, "supplier": {"rating": 4.9}},
                {"moq": 150, "supplier": {}},
                {"supplier": {"rating": 4.7}},
            ]
        }
        mock_requests_get.return_value = mock_response

        client = AlibabaClient()
        data = client.get_supply_chain_data("test")

        self.assertEqual(data['supplier_count'], 1500)
        self.assertAlmostEqual(data['average_supplier_rating'], 4.75)
        self.assertAlmostEqual(data['average_moq'], 125.0)

    @patch('requests.get')
    @patch('os.environ.get')
    def test_alibaba_client_handles_api_error(self, mock_env_get, mock_requests_get):
        """
        Test that the client falls back to mock data when the API call fails.
        """
        mock_env_get.return_value = "test_key_123"
        mock_requests_get.side_effect = requests.exceptions.RequestException("API is down")

        client = AlibabaClient()
        data = client.get_supply_chain_data("error_keyword")

        self.assertIn('supplier_count', data)

    @patch('requests.get')
    @patch('os.environ.get')
    def test_semrush_client_parses_csv_correctly(self, mock_env_get, mock_requests_get):
        """
        Test that the SemrushClient correctly parses a mocked CSV API response.
        """
        mock_env_get.return_value = "test_semrush_key"
        mock_csv_response = "Phrase;Keyword Difficulty;CPC;Search Volume\\r\\nTest Keyword;85.12;1.25;15000"
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = mock_csv_response
        mock_requests_get.return_value = mock_response

        client = SemrushClient()
        data = client.get_competition_data("Test Keyword")

        self.assertEqual(data['keyword'], "Test Keyword")
        self.assertEqual(data['keyword_difficulty'], 85.12)
        self.assertEqual(data['cpc'], 1.25)
        self.assertEqual(data['search_volume'], 15000)

    @patch('redis.StrictRedis')
    @patch('requests.get')
    @patch('os.environ.get')
    def test_semrush_client_broad_strategy(self, mock_env_get, mock_requests_get, mock_redis):
        """
        Test that the SemrushClient's broad strategy aggregates the response correctly.
        """
        mock_env_get.return_value = "test_semrush_key"
        mock_redis.return_value.get.return_value = None
        mock_csv_response = (
            "Phrase;Keyword Difficulty;CPC;Search Volume\\r\\n"
            "related keyword 1;80.0;2.0;10000\\r\\n"
            "related keyword 2;60.0;1.0;5000\\r\\n"
            "related keyword 3;70.0;1.5;7500"
        )
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = mock_csv_response
        mock_requests_get.return_value = mock_response

        client = SemrushClient()
        data = client.get_competition_data("Test Keyword", strategy='broad')

        self.assertAlmostEqual(data['keyword_difficulty'], 70.0)
        self.assertAlmostEqual(data['cpc'], 1.5)
        self.assertEqual(data['search_volume'], 22500)

    @patch('requests.get')
    @patch('os.environ.get')
    def test_amazon_client_review_analysis(self, mock_env_get, mock_requests_get):
        """
        Test that the AmazonClient correctly analyzes a mocked review response.
        """
        mock_env_get.return_value = "test_scraperapi_key"
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "reviews": [
                {"rating": 1}, {"rating": 5}, {"rating": 2},
                {"rating": 4}, {"rating": 1},
            ]
        }
        mock_requests_get.return_value = mock_response

        client = AmazonClient()
        data = client.get_impact_data("test")

        self.assertEqual(data['pain_point_index'], 60.0)
        self.assertEqual(data['total_reviews'], 5)

    def test_tiktok_client_mock_data(self):
        """
        Test that the TikTokClient returns mock data.
        """
        client = TikTokClient()
        score = client.get_trend_score("test")
        self.assertIsInstance(score, float)

class AuthEndpointsTest(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_user_registration_success(self):
        """
        Test that a new user can be created successfully.
        """
        url = '/api/auth/registration/'
        payload = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password1': 'Str0ngP@ssw0rd!',
            'password2': 'Str0ngP@ssw0rd!',
        }
        response = self.client.post(url, payload, format='json')
        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
            f"Registration failed with response: {response.data}"
        )
        self.assertIn('key', response.data)

    def test_user_login_success(self):
        """
        Test that a user can log in successfully.
        """
        User.objects.create_user(username='testuser', email='test@example.com', password='Str0ngP@ssw0rd!')
        url = '/api/auth/login/'
        payload = {
            'username': 'testuser',
            'password': 'Str0ngP@ssw0rd!',
        }
        response = self.client.post(url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('key', response.data)

class CrippsScoreServiceTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testcostuser', password='password')

    def test_s_score_calculation(self):
        """Test S-Score calculation logic."""
        service = CrippsScoreService({})
        supply_data = {'supplier_count': 200, 'average_supplier_rating': 4.8, 'average_moq': 50}
        self.assertAlmostEqual(service._calculate_s_score(supply_data), 96.33, places=2)
        supply_data_missing = {'supplier_count': 150}
        self.assertAlmostEqual(service._calculate_s_score(supply_data_missing), 40.00, places=2)

    def test_c_score_calculation(self):
        """Test the C-Score calculation logic."""
        service = CrippsScoreService({})
        high_comp_data = {'keyword_difficulty': 88.0, 'cpc': 4.5}
        self.assertAlmostEqual(service._calculate_c_score(high_comp_data), 87.85, places=2)
        low_comp_data = {'keyword_difficulty': 15.0, 'cpc': 0.5}
        self.assertAlmostEqual(service._calculate_c_score(low_comp_data), 10.5, places=2)

    def test_p_score_calculation(self):
        """
        Test the P-Score calculation with user-specific cost data.
        """
        product_data = get_mock_product_data()
        service = CrippsScoreService(product_data, user_cost_profile=self.user.cost_profile)
        result = service.calculate_score()
        self.assertAlmostEqual(result['p_score'], 85.69, delta=0.01)

    def test_full_score_calculation(self):
        """
        Test the main calculate_score method integrates all scores correctly.
        """
        product_data = get_mock_product_data()
        service = CrippsScoreService(product_data, user_cost_profile=self.user.cost_profile)
        result = service.calculate_score()

        expected_s_score = 87.59
        self.assertAlmostEqual(result['s_score'], expected_s_score, places=2)
        expected_final_score = 442.74
        self.assertAlmostEqual(result['final_score'], expected_final_score, delta=0.02)

class APIAndFeaturesIntegrationTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.free_user = User.objects.create_user(username='freeuser', password='password')
        self.free_token = Token.objects.create(user=self.free_user)
        self.pro_user = User.objects.create_user(username='prouser', password='password')
        self.pro_user.profile.subscription_tier = 'pro'
        self.pro_user.profile.save()
        self.pro_token = Token.objects.create(user=self.pro_user)

    def test_permission_and_quota(self):
        """
        Test that a 'free' user is forbidden, and a 'pro' user's quota is enforced.
        """
        url = '/api/searches/create/'
        payload = {'keyword': 'test keyword'}
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.free_token.key)
        response = self.client.post(url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.pro_token.key)
        self.pro_user.profile.daily_api_searches_used = 100
        self.pro_user.profile.save()
        response = self.client.post(url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_429_TOO_MANY_REQUESTS)

    @patch('api.tasks.analyze_keyword_and_create_product.delay')
    def test_keyword_search_and_results(self, mock_task):
        """
        Test search creation, task dispatch, and the results endpoint.
        """
        url = '/api/searches/create/'
        payload = {'keyword': 'integration test'}
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.pro_token.key)
        response = self.client.post(url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        import time
        time.sleep(0.1)
        mock_task.assert_called_once()

        search = KeywordSearch.objects.first()
        product = ProductOpportunity.objects.create(keyword_search=search, product_name="Test Product")
        CrippsScore.objects.create(product=product, c_score=1, r_score=1, i_score=1, p_score=1, s_score=1, final_score=123.45)

        results_url = f'/api/searches/{search.id}/'
        response = self.client.get(results_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['products'][0]['crippsscore']['final_score'], 123.45)

    def test_profile_features(self):
        """
        Test that a user's profile is auto-created and can be retrieved and updated.
        """
        new_user = User.objects.create_user(username='newbie', password='password')
        self.assertTrue(hasattr(new_user, 'profile'))
        self.assertEqual(new_user.profile.subscription_tier, 'free')

        url = '/api/profile/'
        token = Token.objects.create(user=new_user)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + token.key)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['subscription_tier'], 'free')

        payload = {'semrush_strategy': 'broad'}
        response = self.client.patch(url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        new_user.refresh_from_db()
        self.assertEqual(UserProfile.objects.get(user=new_user).semrush_strategy, 'broad')

class ManagementCommandsTest(TestCase):
    @patch('api.tasks.analyze_keyword_and_create_product.delay')
    def test_backtest_keywords_command(self, mock_task):
        """
        Test that the `backtest_keywords` command creates searches and dispatches tasks.
        """
        out = StringIO()
        keywords = ["gadget", "kitchenware"]
        call_command('backtest_keywords', *keywords, stdout=out)
        self.assertEqual(KeywordSearch.objects.count(), 2)
        self.assertEqual(mock_task.call_count, 2)
        self.assertIn("All backtest analysis tasks have been dispatched", out.getvalue())
