from app.services.complaint_service import ComplaintService, complaint_service
from app.services.evaluation_service import EvaluationService, evaluation_service


def get_complaint_service() -> ComplaintService:
    """Dependency injection provider for ComplaintService."""
    return complaint_service


def get_evaluation_service() -> EvaluationService:
    """Dependency injection provider for EvaluationService."""
    return evaluation_service
