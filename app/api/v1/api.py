from fastapi import APIRouter

from .cases import cases


router_v1_root = APIRouter()
router_v1_root.include_router(cases.router, prefix="/cases")
