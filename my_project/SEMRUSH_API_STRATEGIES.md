# Semrush API Analysis Strategies

This document outlines the different analysis strategies available for the Semrush API integration. Users can select their preferred strategy through their profile settings. Each strategy offers a different balance between analytical depth, market perspective, and API unit cost.

## 1. Detailed Strategy (`detailed`)

The **Detailed Strategy** is the default option and provides a deep dive into a single, user-specified keyword.

-   **API Endpoint Used:** `phrase_overview`
-   **API Unit Cost:** 10 units per keyword.
-   **Description:** This strategy fetches a comprehensive overview for the exact keyword you enter. It provides precise data on that keyword's search volume, keyword difficulty, and cost-per-click (CPC).

### Pros:
-   **High Precision:** Delivers exact metrics for the target keyword, making it ideal for niche research.
-   **Granular Insights:** Allows for a focused analysis of a specific product idea or search term.

### Cons:
-   **Narrow Focus:** Does not provide a broader market context. A keyword might have low competition, but closely related terms could be highly saturated.
-   **Susceptible to No Data:** Highly specific or long-tail keywords may return no data, leading to a neutral C-Score.

## 2. Broad Strategy (`broad`)

The **Broad Strategy** offers a market-level perspective by analyzing a cluster of related keywords.

-   **API Endpoint Used:** `phrase_related`
-   **API Unit Cost:** 10 units per *group* of 10 related keywords.
-   **Description:** This strategy takes the user-specified keyword, fetches the top 10 most closely related keywords, and then aggregates their data. The final `keyword_difficulty` and `cpc` are *averages* of the related keywords, while the `search_volume` is the *sum* of their individual volumes.

### Pros:
-   **Cost-Effective:** Provides data on multiple keywords for the same cost as a single keyword in the Detailed Strategy.
-   **Market Context:** Offers a better understanding of the overall competition and demand in a market segment, not just for a single term.
-   **Reduces "No Data" Scenarios:** More likely to find data for at least some of the related keywords, providing a more robust analysis.

### Cons:
-   **Less Precision:** The metrics are aggregated and may not perfectly reflect the user's original keyword. The average difficulty could mask the high difficulty of a few key terms.
-   **Potential for Irrelevance:** The related keywords are determined by Semrush and may not all be perfectly aligned with the user's intent.

## How to Choose

-   **Use `detailed` when:** You have a very specific product idea and want to know the competition for that exact search term.
-   **Use `broad` when:** You are exploring a general product category and want to understand the overall market landscape and demand.
