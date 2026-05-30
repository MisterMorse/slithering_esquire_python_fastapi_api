from fastapi import APIRouter
from fastapi.routing import APIRoute

from app.api.v1.api import router_v1_root


def test_router_v1_root_is_api_router():
    assert isinstance(router_v1_root, APIRouter)

def test_router_v1_root_includes_cases_routes_with_prefix():
    route_paths = {
        route.path
        for route in router_v1_root.routes
        if isinstance(route, APIRoute)
    }

    assert "/cases" in route_paths
