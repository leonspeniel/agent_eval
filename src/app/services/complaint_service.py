import logging
import uuid
from typing import Any, Dict, List

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from app.core.config import settings
from app.agents.agent import get_complaint_agent

logger = logging.getLogger(__name__)


def parse_adk_output_to_dictionary(events: List[Any]) -> Dict[str, Any]:
    """Parses a sequence of ADK event objects and extracts a clean predicted trajectory 
    and the final text response.
    
    Args:
        events: The list of google.adk.events.Event objects.
    """
    predicted_trajectory = []
    response_parts = []
    
    for event in events:
        # 1. Parse Tool Calls
        if hasattr(event, "get_function_calls"):
            function_calls = event.get_function_calls()
            if function_calls:
                for fn_call in function_calls:
                    # Convert args to standard python dict
                    args = {}
                    if fn_call.args:
                        # Some versions might return standard dict or a structured Map
                        try:
                            args = dict(fn_call.args)
                        except (ValueError, TypeError):
                            args = getattr(fn_call, "args", {})
                    
                    predicted_trajectory.append({
                        "tool_name": fn_call.name,
                        "tool_input": args
                    })
        
        # 2. Extract Response Text parts
        if hasattr(event, "content") and event.content:
            parts = getattr(event.content, "parts", [])
            if parts:
                for part in parts:
                    if hasattr(part, "text") and part.text:
                        response_parts.append(part.text)
                        
    return {
        "predicted_trajectory": predicted_trajectory,
        "response": "".join(response_parts).strip()
    }


class ComplaintService:
    def __init__(self, session_service: InMemorySessionService = None):
        # Use simple in-memory session store for tracking conversation turns
        self.session_service = session_service or InMemorySessionService()
        self.agent = get_complaint_agent(settings.MODEL_NAME)
        self.app_name = "customer_complaint_app"

    async def handle_complaint(
        self, 
        message: str, 
        session_id: str = None, 
        user_id: str = "user_one"
    ) -> Dict[str, Any]:
        """Asynchronously runs the complaint agent and parses the conversation history."""
        if not session_id:
            session_id = str(uuid.uuid4())
            
        logger.info(f"Processing customer complaint. Session: {session_id}, User: {user_id}")
        
        # Create the session if it doesn't already exist in the in-memory store
        try:
            await self.session_service.create_session(
                app_name=self.app_name, 
                user_id=user_id, 
                session_id=session_id
            )
        except Exception:
            # Session might already exist, which is fine for multi-turn chats
            pass

        runner = Runner(
            agent=self.agent, 
            app_name=self.app_name, 
            session_service=self.session_service
        )

        content = types.Content(role="user", parts=[types.Part(text=message)])
        
        # Collect all runtime events
        events = []
        async for event in runner.run_async(
            user_id=user_id, 
            session_id=session_id, 
            new_message=content
        ):
            events.append(event)

        # Parse collected events
        parsed_outcome = parse_adk_output_to_dictionary(events)
        parsed_outcome["session_id"] = session_id
        
        logger.info(f"Complaint handled successfully. Session: {session_id}")
        return parsed_outcome


# Singleton instance
complaint_service = ComplaintService()
