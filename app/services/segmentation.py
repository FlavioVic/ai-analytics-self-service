"""
Customer segmentation using KMeans over RFM features.

Segment names are derived from the cluster profiles rather than being
generic labels — a cluster with high monetary value and low recency
gets a more meaningful name than "Segment 1".
"""
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sqlalchemy.orm import Session

from app.core.logger import log
from app.models.customer import Customer
from app.models.customer_segment import CustomerSegment
from app.services import feature_engineering

# Names assigned in order from highest to lowest composite RFM score.
# Composite score = monetary (desc) + frequency (desc) − recency (asc).
_SEGMENT_PROFILES = [
    ("VIP", "Alto valor, compras frequentes e recentes."),
    ("Fiel", "Compras regulares com bom histórico de gastos."),
    ("Casual", "Compra ocasionalmente, potencial de crescimento."),
    ("Inativo", "Última compra há muito tempo, requer reativação."),
]

_MIN_SEGMENTS = 2
_MAX_SEGMENTS = 10


def run_customer_segmentation(db: Session, num_segments: int = 4) -> None:
    if not (_MIN_SEGMENTS <= num_segments <= _MAX_SEGMENTS):
        raise ValueError(
            f"num_segments must be between {_MIN_SEGMENTS} and {_MAX_SEGMENTS}, "
            f"got {num_segments}."
        )

    log.info("Iniciando segmentação de clientes com {} clusters...", num_segments)

    rfm_df = feature_engineering.get_customer_features(db)
    if rfm_df.empty:
        log.warning("Nenhum cliente com pedido completed encontrado — segmentação abortada.")
        return

    if len(rfm_df) < num_segments:
        log.warning(
            "Apenas {} clientes disponíveis — reduzindo para {} clusters.",
            len(rfm_df),
            len(rfm_df),
        )
        num_segments = len(rfm_df)

    # Normalize and cluster
    features = rfm_df[["recency", "frequency", "monetary"]].values
    scaler = StandardScaler()
    scaled = scaler.fit_transform(features)

    kmeans = KMeans(n_clusters=num_segments, random_state=42, n_init=10)
    rfm_df = rfm_df.copy()
    rfm_df["cluster"] = kmeans.fit_predict(scaled)

    # Rank clusters by composite score: high monetary + high frequency − high recency
    centers = pd.DataFrame(
        kmeans.cluster_centers_,
        columns=["recency_s", "frequency_s", "monetary_s"],
    )
    # Invert recency (lower raw recency = better = should score higher)
    centers["score"] = centers["monetary_s"] + centers["frequency_s"] - centers["recency_s"]
    centers["rank"] = centers["score"].rank(ascending=False).astype(int) - 1  # 0-indexed

    # Pad profile list if num_segments > predefined profiles
    profiles = list(_SEGMENT_PROFILES)
    while len(profiles) < num_segments:
        idx = len(profiles) + 1
        profiles.append((f"Segmento {idx}", f"Segmento adicional {idx}."))

    cluster_to_name = {
        row.Index: profiles[row.rank][0]
        for row in centers.reset_index().itertuples()
    }
    cluster_to_desc = {
        row.Index: profiles[row.rank][1]
        for row in centers.reset_index().itertuples()
    }

    # Upsert segments in a single transaction
    segment_id_map: dict[int, int] = {}
    try:
        for cluster_idx in range(num_segments):
            name = cluster_to_name[cluster_idx]
            desc = cluster_to_desc[cluster_idx]
            segment = (
                db.query(CustomerSegment)
                .filter(CustomerSegment.segment_name == name)
                .first()
            )
            if segment:
                segment.description = desc
            else:
                segment = CustomerSegment(segment_name=name, description=desc)
                db.add(segment)
            db.flush()
            segment_id_map[cluster_idx] = segment.id

        # Bulk-update customers — one query per segment instead of per customer
        for cluster_idx, segment_id in segment_id_map.items():
            customer_ids = rfm_df.loc[
                rfm_df["cluster"] == cluster_idx, "customer_id"
            ].tolist()
            if customer_ids:
                db.query(Customer).filter(Customer.id.in_(customer_ids)).update(
                    {"segment_id": segment_id}, synchronize_session=False
                )

        db.commit()
        log.info(
            "Segmentação concluída: {} clientes distribuídos em {} segmentos.",
            len(rfm_df),
            num_segments,
        )
    except Exception as exc:
        db.rollback()
        log.error("Falha na segmentação, rollback executado: {}", exc)
        raise
