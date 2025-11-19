# backend/api/management/commands/backtest_keywords.py
from django.core.management.base import BaseCommand
from api.models import KeywordSearch
from api.tasks import analyze_keyword_and_create_product

class Command(BaseCommand):
    help = 'Triggers a C-R-I-P-S analysis for a list of provided keywords for backtesting purposes.'

    def add_arguments(self, parser):
        # Define a positional argument that can accept one or more keywords
        parser.add_argument('keywords', nargs='+', type=str, help='A list of keywords to backtest.')

    def handle(self, *args, **options):
        """
        The main logic of the management command.
        """
        keywords = options['keywords']

        self.stdout.write(self.style.SUCCESS(f"Starting backtest for {len(keywords)} keyword(s)..."))

        for keyword in keywords:
            # Create a KeywordSearch instance for the keyword
            search = KeywordSearch.objects.create(keyword=keyword)

            # Trigger the Celery background task for analysis
            analyze_keyword_and_create_product.delay(
                keyword=search.keyword,
                search_id=search.id
            )

            self.stdout.write(f"  - Dispatched analysis for '{keyword}'. Track with Search ID: {search.id}")

        self.stdout.write(self.style.SUCCESS("All backtest analysis tasks have been dispatched successfully."))
