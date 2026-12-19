import logging
from typing import Optional

from fastapi import APIRouter, Query, status, HTTPException
from fastapi.responses import JSONResponse


from src.chatbot.services import customer_service

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/")
async def get_latest_customers(limit: Optional[int] = Query(default=None, ge=1)):
    try:
        customers = await customer_service.get_latest_customers(
            limit if limit else None
        )
        return JSONResponse(content={"success": True, "data": customers})
    except Exception:
        logger.exception("Failed to fetch customers")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"success": False, "message": "Failed to fetch customers."},
        )


@router.get("/{customer_id}")
async def get_customer_by_id(customer_id: str):
    try:
        customer = await customer_service.get_customer_by_id(customer_id)
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"success":False, "message": "Customer not found."}
            )
        return JSONResponse(content={"success": True, "data": customer})
    except HTTPException:
        raise
    except Exception:
        logger.exception("Failed to fetch customer %s", customer_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"success": False, "message": "Failed to fetch customer."},
        )
