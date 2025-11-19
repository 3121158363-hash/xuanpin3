# backend/api/services.py

class CrippsScoreService:
    """
    A service to calculate the C-R-I-P-S score for a product opportunity.
    """
    def __init__(self, product_data, user_cost_profile=None, weights=None):
        self.product_data = product_data
        self.user_cost_profile = user_cost_profile
        if weights:
            self.weights = weights
        else:
            # Default weights - can be tuned later
            self.weights = {
                'w1_reach': 1.5,
                'w2_impact': 2.0,
                'w3_profitability': 1.8,
                'w4_supply_chain': 1.2,
                'w5_competition': 1.0, # This is a penalty
            }

    def _normalize(self, value, min_val, max_val, reverse=False):
        """Normalizes a value to a 0-100 scale."""
        if max_val == min_val:
            return 50.0  # Return a neutral score if the range is zero
        # Ensure value is within bounds
        value = max(min(value, max_val), min_val)

        normalized = 100 * (value - min_val) / (max_val - min_val)

        if reverse:
            return 100 - normalized
        return normalized

    def _calculate_s_score(self, supply_data: dict) -> float:
        """
        Calculates a normalized S-Score (Supply Chain Score) from raw data.
        The score is based on supplier count, rating, and MOQ.
        """
        if not supply_data:
            return 0.0

        # Score for supplier count (ideal range is 100-300)
        supplier_count = supply_data.get('supplier_count', 0)
        if 100 <= supplier_count <= 300:
            count_score = 100
        elif supplier_count < 100:
            count_score = self._normalize(supplier_count, 0, 100) # Penalize for being too low
        else:
            # Penalize for being too high (saturated)
            count_score = self._normalize(supplier_count, 300, 1500, reverse=True)

        # Score for supplier rating (ideal is 4.5+)
        rating = supply_data.get('average_supplier_rating', 0)
        rating_score = self._normalize(rating, 3.5, 4.9)

        # Score for Minimum Order Quantity (lower is better)
        moq = supply_data.get('average_moq', 1000)
        moq_score = self._normalize(moq, 10, 1000, reverse=True)

        # Final S-Score is a weighted average of the sub-scores
        s_score = (count_score * 0.4) + (rating_score * 0.4) + (moq_score * 0.2)
        return round(s_score, 2)

    def _calculate_c_score(self, competition_data: dict) -> float:
        """
        Calculates a composite C-Score (Competition Score) from Semrush data.
        This is a penalty score, where a higher value means more competition.
        It's a weighted average of Keyword Difficulty and CPC.
        """
        if not competition_data:
            return 50.0  # Return a neutral score if data is missing

        # Keyword Difficulty (already on a 0-100 scale)
        kd_score = competition_data.get('keyword_difficulty', 50.0)

        # Normalize CPC. Let's assume a high CPC is between $1 and $5.
        cpc = competition_data.get('cpc', 1.0) # Assume a neutral CPC if not present
        cpc_score = self._normalize(cpc, 1.0, 5.0)

        # Final C-Score is a weighted average: 70% KD, 30% CPC
        c_score = (kd_score * 0.7) + (cpc_score * 0.3)

        return round(c_score, 2)

    def _calculate_i_score(self, impact_data: dict) -> float:
        """
        Calculates a normalized I-Score (Impact Score) from the pain point index.
        A higher pain point index indicates a higher I-Score.
        """
        if not impact_data:
            return 0.0

        # The pain_point_index is already on a 0-100 scale.
        # We can add a small bonus for a high number of reviews, as it indicates a mature market.
        total_reviews = impact_data.get('total_reviews', 0)
        review_bonus = self._normalize(total_reviews, 50, 1000) # Bonus kicks in after 50 reviews

        base_score = impact_data.get('pain_point_index', 0)

        # Combine base score and bonus, but cap the total score at 100
        i_score = min(base_score + (review_bonus * 0.1), 100) # Bonus has a 10% weight

        return round(i_score, 2)

    def _calculate_p_score(self, sale_price: float) -> float:
        """
        Calculates a normalized P-Score (Profitability Score) based on user costs.
        """
        if not self.user_cost_profile or sale_price <= 0:
            # Return a neutral score if no cost profile or price is provided
            return 50.0

        # Unpack user costs
        cogs = self.user_cost_profile.cost_of_goods_sold
        shipping = self.user_cost_profile.shipping_cost
        referral_fee_pct = self.user_cost_profile.amazon_referral_fee
        ad_spend_pct = self.user_cost_profile.ad_spend_percentage

        # Calculate profit margin
        revenue = sale_price
        total_costs = cogs + shipping + (revenue * referral_fee_pct) + (revenue * ad_spend_pct)
        profit = revenue - total_costs
        profit_margin = (profit / revenue) * 100

        # Normalize the profit margin to our 0-100 scale.
        # Let's assume a healthy margin is between 15% and 50%.
        return self._normalize(profit_margin, 15, 50)

    def _calculate_r_score(self, google_trends_score: float, tiktok_trend_score: float) -> float:
        """
        Calculates a composite R-Score (Reach) by combining Google Trends and TikTok data.
        """
        # Weighted average: 70% Google Trends, 30% TikTok Trends
        r_score = (google_trends_score * 0.7) + (tiktok_trend_score * 0.3)
        return round(r_score, 2)

    def calculate_score(self):
        """
        Calculates the final C-R-I-P-S score based on the product data.
        """
        # Calculate the composite R-Score
        google_trends_score = self.product_data.get('reach_score', 0)
        tiktok_trend_score = self.product_data.get('tiktok_trend_score', 0)
        r_score = self._calculate_r_score(google_trends_score, tiktok_trend_score)

        # Calculate I, P, S, and C Scores from their respective raw data dictionaries
        impact_data = self.product_data.get('impact_data', {})
        i_score = self._calculate_i_score(impact_data)

        # The P-Score requires the estimated sale price from product data
        sale_price = self.product_data.get('sale_price', 0)
        p_score = self._calculate_p_score(sale_price)

        supply_chain_data = self.product_data.get('supply_chain_data', {})
        s_score = self._calculate_s_score(supply_chain_data)

        competition_data = self.product_data.get('competition_data', {})
        c_score = self._calculate_c_score(competition_data) # Higher is worse

        # Final weighted score calculation
        final_score = (
            (self.weights['w1_reach'] * r_score) +
            (self.weights['w2_impact'] * i_score) +
            (self.weights['w3_profitability'] * p_score) +
            (self.weights['w4_supply_chain'] * s_score) -
            (self.weights['w5_competition'] * c_score)
        )
        final_score = max(final_score, 0) # Ensure score doesn't go below zero

        return {
            'r_score': r_score,
            'i_score': i_score,
            'p_score': p_score,
            's_score': s_score,
            'c_score': c_score,
            'final_score': round(final_score, 2),
        }

def get_mock_product_data():
    """
    Returns mock data for a product to test the scoring service.
    This will be replaced by real data from APIs.
    """
    return {
        'reach_score': 75.0,        # From Google Trends
        'tiktok_trend_score': 95.0, # From TikTok
        'sale_price': 49.99,        # Estimated sale price in USD
        'impact_data': {
            'pain_point_index': 85.0,
            'total_reviews': 250,
        },
        'supply_chain_data': {
            'supplier_count': 150,
            'average_supplier_rating': 4.6,
            'average_moq': 200,
        },
        'competition_data': {
            'keyword_difficulty': 60.1,
            'cpc': 1.80,
            'search_volume': 85000,
        }
    }
