# Caso de uso: segmentação de clientes (KMeans sobre RFM)
from sqlalchemy.orm import Session

from app.services import segmentation


# Executa segmentação e atualiza segment_id dos clientes no banco
def run_segmentation(db: Session, num_segments: int = 4) -> None:
    segmentation.run_customer_segmentation(db, num_segments=num_segments)
