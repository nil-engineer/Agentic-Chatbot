from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse

from src.chatbot.mcp_app.client.mcp_client_service import mcp_client
from src.chatbot.services.gemini_service import gemini
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/")
async def chat(message: str, model: str = "gemini"):
    if not message.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"success": False, "message": "Message is required"}
        )
    selected_model = model.lower() or "gemini"
    if selected_model != "gemini":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"success": False, "message": f"Unsupported model: {model}"},
        )
    try:
        async with mcp_client.session_scope() as mcp:
            gemini_response = await gemini.generate_response_with_tools(message, mcp)
            return JSONResponse(content={"success": True, "data": gemini_response})
    except Exception:
        logger.exception("Agent route failed")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"success": False, "message": "Agent request failed."}
        )
