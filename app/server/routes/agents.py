from typing import Any

from fastapi import APIRouter

from app.server.response_schemas import base as base_response_schemas
from app.server.services.agents import AgentService

router = APIRouter()


@router.get('/agents', description='Get all agents', responses=base_response_schemas.json_response_schemas['agents']['get_agents_response_schemas.json'])
async def get_agents() -> dict[str, Any]:
    """
    Get all agents
    Args:
        None
    Returns:
        Dict containing the response success message id and status
    """
    data = await AgentService().get_agents()
    return {'data': data, 'status': 'SUCCESS'}
