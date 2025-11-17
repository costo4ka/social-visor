from fastapi import APIRouter

from app.api.routes import (
    audiences,
    card_relationships,
    cards,
    experiments,
    hypotheses,
    items,
    login,
    private,
    users,
    utils,
)
from app.core.config import settings

api_router = APIRouter()
api_router.include_router(login.router)
api_router.include_router(users.router)
api_router.include_router(utils.router)
api_router.include_router(items.router)
api_router.include_router(audiences.router)
api_router.include_router(cards.router)
api_router.include_router(card_relationships.router)
api_router.include_router(hypotheses.router)
api_router.include_router(experiments.router)


if settings.ENVIRONMENT == "local":
    api_router.include_router(private.router)
