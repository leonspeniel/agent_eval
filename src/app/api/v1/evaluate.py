import logging
from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_evaluation_service
from app.services.evaluation_service import EvaluationService
from app.schemas.evaluation import EvalRequest, EvalResponse

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/evaluate",
    response_model=EvalResponse,
    status_code=status.HTTP_200_OK,
    summary="Trigger the automated evaluation suite for the complaint agent"
)
async def trigger_evaluation(
    request: EvalRequest,
    service: EvaluationService = Depends(get_evaluation_service)
) -> EvalResponse:
    """Runs the Vertex AI Evaluation Gen AI EvalTask over the evaluation dataset.
    Computes trajectory metrics, safety, coherence, and custom response following scores.
    """
    try:
        # Trigger evaluation (which has a graceful local simulated fallback if unauthenticated)
        result = service.run_eval(
            project_id=request.project_id,
            location=request.location,
            bucket_uri=request.bucket_uri,
            experiment_name=request.experiment_name
        )
        return EvalResponse(
            experiment_name=result["experiment_name"],
            experiment_run_name=result["experiment_run_name"],
            dataset_size=result["dataset_size"],
            summary_metrics=result["summary_metrics"],
            details=result["details"]
        )
    except Exception as e:
        logger.error(f"Error executing agent evaluation suite: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred during evaluation run: {str(e)}"
        )
