import logging
from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_complaint_service
from app.services.complaint_service import ComplaintService
from app.schemas.chat import ChatRequest, ChatResponse

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/chat", 
    response_model=ChatResponse, 
    status_code=status.HTTP_200_OK,
    summary="Submit a customer complaint to the agentic workflow"
)
async def submit_complaint(
    request: ChatRequest,
    service: ComplaintService = Depends(get_complaint_service)
) -> ChatResponse:
    """Submits a customer's message or complaint, processes it via the ADK Complaint Agent, 
    and returns the agent's textual response alongside the executed trajectory of tools.
    """
    try:
        result = await service.handle_complaint(
            message=request.message,
            session_id=request.session_id,
            user_id=request.user_id
        )
        return ChatResponse(
            response=result["response"],
            predicted_trajectory=result["predicted_trajectory"],
            session_id=result["session_id"]
        )
    except Exception as e:
        logger.error(f"Error handling customer complaint chat: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while resolving your complaint: {str(e)}"
        )
