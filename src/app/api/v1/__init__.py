from fastapi import APIRouter

from app.api.v1.chat import router as chat_router
from app.api.v1.evaluate import router as eval_router

v1_router = APIRouter()
v1_router.include_router(chat_router, tags=["chat"])
v1_router.include_router(eval_router, tags=["evaluation"])
