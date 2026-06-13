from unittest.mock import patch
from fastapi.testclient import TestClient


def test_health_check(client: TestClient):
    """Verifies welcome and health status endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"
    assert "Customer Complaint Agent" in data["service"]


def test_chat_endpoint_structure(client: TestClient):
    """Verifies that /chat parses payloads and returns valid schemas using mock handlers."""
    mock_response = {
        "response": "I have looked up your order ORD-101 and it has been shipped.",
        "predicted_trajectory": [
            {"tool_name": "get_order_details", "tool_input": {"order_id": "ORD-101"}}
        ],
        "session_id": "session-123"
    }
    
    # Patch the handle_complaint method of complaint_service to return our mock
    with patch("app.services.complaint_service.ComplaintService.handle_complaint") as mock_handle:
        mock_mock_result = {
            "response": mock_response["response"],
            "predicted_trajectory": mock_response["predicted_trajectory"],
            "session_id": mock_response["session_id"]
        }
        mock_handle.return_value = mock_mock_result
        
        payload = {"message": "Where is my order ORD-101?"}
        response = client.post("/api/v1/chat", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        assert data["response"] == mock_response["response"]
        assert len(data["predicted_trajectory"]) == 1
        assert data["predicted_trajectory"][0]["tool_name"] == "get_order_details"
        assert data["session_id"] == "session-123"


def test_evaluate_endpoint_structure(client: TestClient):
    """Verifies /evaluate validation and fallback response schema structures."""
    mock_eval_response = {
        "experiment_name": "complaint-agent-eval",
        "experiment_run_name": "run-test1",
        "dataset_size": 2,
        "summary_metrics": {
            "trajectory_exact_match/mean": 1.0,
            "response_follows_trajectory/mean": 0.9
        },
        "details": [
            {
                "prompt": "Test prompt",
                "reference_trajectory": [{"tool_name": "get_order_details"}],
                "predicted_trajectory": [{"tool_name": "get_order_details"}],
                "response": "Refund issued.",
                "trajectory_exact_match/score": 1.0
            }
        ]
    }
    
    with patch("app.services.evaluation_service.EvaluationService.run_eval") as mock_eval:
        mock_eval.return_value = mock_eval_response
        
        payload = {}
        response = client.post("/api/v1/evaluate", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        assert data["experiment_name"] == "complaint-agent-eval"
        assert data["dataset_size"] == 2
        assert "trajectory_exact_match/mean" in data["summary_metrics"]
        assert len(data["details"]) == 1
