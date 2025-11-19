# C-R-I-P-S Model Backtesting Framework

This document provides instructions on how to use the built-in backtesting framework to validate the effectiveness of the C-R-I-P-S scoring model.

## 1. The Purpose of Backtesting

Backtesting is the process of testing a predictive model on historical data. In our context, it means feeding the C-R-I-P-S model with keywords of products that were **known successes** in the past to see if our model would have given them a high score *before* they became successful.

If the model consistently gives high scores to historical "winners," it gives us confidence in its ability to predict future "winners."

## 2. How to Use the Backtesting Command

We have created a custom Django management command to make this process easy.

### Prerequisites

- Ensure you have a running Celery worker to process the analysis tasks. You can start one with the following command from the project root:
  ```bash
  celery -A core worker -l info
  ```
- Make sure your database and other services (like Redis) are running.

### Command Syntax

The command is named `backtest_keywords` and it accepts one or more keywords as arguments.

```bash
python backend/manage.py backtest_keywords "keyword one" "keyword two" "another keyword"
```

### Example Usage

Let's say we know that "air fryer" and "fidget spinner" were huge product trends in the past. We can test our model against them like this:

```bash
python backend/manage.py backtest_keywords "air fryer" "fidget spinner"
```

### Expected Output

The command will dispatch a background analysis task for each keyword and print the corresponding `Search ID` to the console.

```
Starting backtest for 2 keyword(s)...
  - Dispatched analysis for 'air fryer'. Track with Search ID: 101
  - Dispatched analysis for 'fidget spinner'. Track with Search ID: 102
All backtest analysis tasks have been dispatched successfully.
```

You can use these `Search ID`s to look up the results in the Django admin interface or directly in the database (`api_crippsscore` table) once the analysis is complete.

## 3. Best Practices for Selecting Keywords

The quality of your backtesting results depends entirely on the quality of your input keywords.

- **Choose Clear "Winners":** Select products that were unambiguously successful and had a clear breakout period (e.g., "weighted blanket", "sunset lamp").
- **Be Specific:** Instead of "shoes," use a more specific, trend-based keyword like "chunky platform sneakers."
- **Use Historical Data:** The ideal keywords are for products that trended 6-18 months ago. This gives enough time for their success to be evident, but is recent enough that the data sources are still relevant.
- **Test a Variety:** Include products from different categories (e.g., kitchen, electronics, fashion, home goods) to test the model's versatility.
- **Include "Losers" (Optional but Recommended):** To test for false positives, you can also include keywords for products that were hyped but ultimately failed to gain significant market traction. A good model should give these a low score.

By systematically testing the model against a curated list of historical keywords, we can iteratively tune the C-R-I-P-S weights and improve its predictive accuracy.
