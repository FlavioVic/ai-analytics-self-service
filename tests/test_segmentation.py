"""
Tests for the customer segmentation endpoint and use case validation.
"""
import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


class TestSegmentationEndpoint:
    def test_run_job_returns_202(self):
        response = client.post("/api/v1/segments/run")
        assert response.status_code == 202
        assert "background" in response.json()["message"].lower()

    def test_run_job_custom_num_segments(self):
        response = client.post("/api/v1/segments/run?num_segments=3")
        assert response.status_code == 202
        assert "3 segmentos" in response.json()["message"]

    def test_run_job_rejects_num_segments_below_minimum(self):
        response = client.post("/api/v1/segments/run?num_segments=1")
        assert response.status_code == 422

    def test_run_job_rejects_num_segments_above_maximum(self):
        response = client.post("/api/v1/segments/run?num_segments=11")
        assert response.status_code == 422

    def test_list_segments_returns_list(self):
        response = client.get("/api/v1/segments/")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_get_nonexistent_segment_returns_404(self):
        response = client.get("/api/v1/segments/999999")
        assert response.status_code == 404


class TestSegmentationValidation:
    def test_invalid_num_segments_raises(self):
        from app.services.segmentation import run_customer_segmentation
        with pytest.raises(ValueError, match="num_segments must be between"):
            run_customer_segmentation(None, num_segments=0)  # type: ignore

    def test_too_many_segments_raises(self):
        from app.services.segmentation import run_customer_segmentation
        with pytest.raises(ValueError, match="num_segments must be between"):
            run_customer_segmentation(None, num_segments=999)  # type: ignore
