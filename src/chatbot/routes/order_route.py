import logging
from typing import Optional

from fastapi import APIRouter, Query, status, HTTPException
from fastapi.responses import JSONResponse

from src.chatbot.services import order_service

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/", status_code=200)
async def get_all_orders(limit: Optional[int] = Query(default=None, ge=1)):
    try:
        orders = await order_service.get_latest_orders(limit if limit else None)
        return JSONResponse(content={"success": True, "data": orders})
    except Exception:
        logger.exception("Failed to fetch orders")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "message": "Failed to fetch orders.",
            },
        )


@router.get("/{order_id}", status_code=200)
async def get_order_by_id(order_id: str):
    try:
        order = await order_service.get_order_by_id(order_id)
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"success": False, "message": "Order not found."},
            )
        return JSONResponse(content={"success": True, "data": order})

    except HTTPException:
        raise
    except Exception:
        logger.exception("Failed to fetch order %s", order_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"success": False, "message": "Failed to fetch order."},
        )
