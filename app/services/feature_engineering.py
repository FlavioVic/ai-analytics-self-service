"""
RFM feature calculation for customer segmentation.

Computes Recency, Frequency, and Monetary value per customer using a
single aggregation query — no full-table loads into memory.

Business rules applied:
- Only orders with status = 'completed' count as real purchases.
- Monetary value uses net revenue: quantity × price × (1 − discount%).
- Recency is the number of days since the customer's last completed order.
"""
import pandas as pd
from sqlalchemy import text
from sqlalchemy.orm import Session

_RFM_SQL = """
SELECT
    o.customer_id,
    EXTRACT(EPOCH FROM (NOW() - MAX(o.order_date))) / 86400.0  AS recency,
    COUNT(DISTINCT o.id)                                        AS frequency,
    COALESCE(
        SUM(
            oi.quantity
            * oi.price_at_time_of_purchase
            * (1.0 - COALESCE(oi.discount_percent, 0) / 100.0)
        ),
        0
    )                                                           AS monetary
FROM orders o
JOIN order_items oi ON oi.order_id = o.id
WHERE o.status = 'completed'
GROUP BY o.customer_id
HAVING COUNT(DISTINCT o.id) > 0
"""


def get_customer_features(db: Session) -> pd.DataFrame:
    """
    Returns a DataFrame with one row per customer that has at least one
    completed order, containing the RFM features:

    - customer_id  (int)
    - recency      (float, days since last order — lower is better)
    - frequency    (int,   number of distinct completed orders)
    - monetary     (float, net revenue after discounts)
    """
    result = db.execute(text(_RFM_SQL))
    rows = result.fetchall()
    columns = list(result.keys())

    if not rows:
        return pd.DataFrame(columns=["customer_id", "recency", "frequency", "monetary"])

    return pd.DataFrame(rows, columns=columns).astype(
        {"customer_id": int, "recency": float, "frequency": int, "monetary": float}
    )
