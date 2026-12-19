import logging
from typing import Optional

from fastapi import APIRouter, Query, HTTPException, status
from fastapi.responses import JSONResponse

from src.chatbot.services.weather_service import fetch_weather_data

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/", status_code=200)
async def get_weather_data(location: Optional[str] = Query(default=None)):

    try:
        if not location or not location.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "success": False,
                    "message": "Query parameter 'location' is required. Example: ?location=London",
                },
            )
        weather_data = await fetch_weather_data(location)
        return JSONResponse(content={"success": True, "data": weather_data})
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Weather API error:%s", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "message": "Unable to fetch weather data. Please try again later.",
            },
        )
