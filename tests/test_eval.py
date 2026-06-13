import pandas as pd
from app.services.evaluation_service import evaluation_service, generate_run_id


def test_evaluation_service_metadata():
    """Verifies evaluation service run ID generation and dataset structures."""
    run_id = generate_run_id()
    assert len(run_id) == 6
    assert run_id.isalnum()

    df = evaluation_service._get_dataset()
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 5
    assert "prompt" in df.columns
    assert "reference_trajectory" in df.columns


from unittest.mock import patch, AsyncMock

def test_evaluation_simulated_fallback():
    """Verifies that the simulated fallback logic runs successfully and produces correct keys."""
    df = evaluation_service._get_dataset().head(2) # Take small slice
    
    async def mock_handle_complaint(message, session_id=None, user_id="user_one"):
        if "ORD-101" in message:
            return {
                "response": "Refund issued.",
                "predicted_trajectory": [
                    {"tool_name": "get_order_details", "tool_input": {"order_id": "ORD-101"}},
                    {"tool_name": "issue_refund", "tool_input": {"order_id": "ORD-101", "amount": 89.99, "reason": "Defective item"}}
                ],
                "session_id": session_id or "session-123"
            }
        else:
            return {
                "response": "Replacement scheduled.",
                "predicted_trajectory": [
                    {"tool_name": "get_order_details", "tool_input": {"order_id": "ORD-505"}},
                    {"tool_name": "schedule_replacement", "tool_input": {"order_id": "ORD-505", "item_name": "Voice-Controlled Smart Speaker", "reason": "Cracked shell"}}
                ],
                "session_id": session_id or "session-123"
            }

    with patch("app.services.complaint_service.ComplaintService.handle_complaint", new_callable=AsyncMock, side_effect=mock_handle_complaint):
        result = evaluation_service._run_fallback_simulated_eval("run-testfallback", df)
    
    assert result["experiment_run_name"] == "run-testfallback"
    assert result["dataset_size"] == 2
    assert "trajectory_exact_match/mean" in result["summary_metrics"]
    assert "response_follows_trajectory/mean" in result["summary_metrics"]
    
    details = result["details"]
    assert len(details) == 2
    assert "trajectory_exact_match/score" in details[0]
    assert "response_follows_trajectory/score" in details[0]
    assert "response" in details[0]
