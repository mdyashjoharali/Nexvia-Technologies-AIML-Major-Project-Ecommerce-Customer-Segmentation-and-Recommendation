# E-Commerce Customer Segmentation & Recommendation Analysis

**Author:** MD Yash Johar Ali  
**Project:** Nexvia Technologies AI & ML Internship, Day 41 onward

> **Dataset notice:** The transactions are synthetically generated for educational demonstration, not real customer purchases.

## Project goal
Analyze shopping behavior, engineer RFM features, cluster customers using K-Means, and suggest products through cosine similarity of customer purchase patterns.

## Files
- `ecommerce_segmentation.py`: complete executable workflow
- `ecommerce_analysis.ipynb`: Jupyter notebook runner
- `transactions_raw.csv`, `transactions_cleaned.csv`: original and cleaned synthetic transactions
- `customer_features_segments.csv`: customer RFM features and segment assignment
- `segment_profiles.csv`: business-friendly cluster summaries
- `product_similarity.csv`: product-to-product cosine similarity
- `01_elbow.png`, `02_silhouette.png`, `03_customer_clusters.png`, `04_monetary_histogram.png`, `05_segment_sizes.png`: analysis visualizations
- `sample_output.txt`: example run summary
- `business_insights.md`: suggested segment actions and limitations

## How to run
1. `pip install -r requirements.txt`
2. `python ecommerce_segmentation.py`
3. Optionally open `ecommerce_analysis.ipynb` in Jupyter and run all cells.

## Workflow
1. Generate and clean transaction data, removing duplicates and invalid quantities.
2. Compute Recency (days since last purchase), Frequency (unique invoices), Monetary (total value), items and average order value.
3. Apply `log1p` and StandardScaler to RFM inputs.
4. Evaluate K-Means k=2..8 using elbow and silhouette metrics.
5. Assign clusters, generate business-friendly segment profiles, and create plots.
6. Construct customer-product matrix, compute cosine similarity, recommend unseen products based on purchased items.

## Caveats
- Segment labels are descriptive and simplified. Clustering does not reveal a single objectively correct customer category.
- Cosine recommendations are illustrative and cannot guarantee relevance.
- Generated records are not evidence of real consumer behavior or commercial performance.

## Author
MD Yash Johar Ali
