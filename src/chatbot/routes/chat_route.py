import logging

from fastapi import APIRouter, status, HTTPException
from fastapi.responses import JSONResponse

from src.chatbot.services.gemini_service import gemini

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/")
async def generate_response(message: str):
    if not message.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"success": False, "message": "Message is required."}
        )

    try:
        response = await gemini.generate_response(message)
        return JSONResponse(content={"success": True, "data": response})
    except Exception:
        logger.exception("Chat route failed")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"success": False, "message": "Failed to get a response from AI."},
        )
