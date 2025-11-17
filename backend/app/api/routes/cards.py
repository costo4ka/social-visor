import uuid
from typing import Any

from fastapi import APIRouter, HTTPException
from sqlmodel import func, select

from app.api.deps import CurrentUser, SessionDep
from app.models import Audience, Card, CardCreate, CardPublic, CardUpdate, CardsPublic, Message

router = APIRouter(prefix="/cards", tags=["cards"])


def _get_audience_with_access(
    session: SessionDep, current_user: CurrentUser, audience_id: uuid.UUID
) -> Audience:
    audience = session.get(Audience, audience_id)
    if not audience:
        raise HTTPException(status_code=404, detail="Audience not found")
    if not current_user.is_superuser and audience.owner_id != current_user.id:
        raise HTTPException(status_code=400, detail="Not enough permissions")
    return audience


def _get_card_with_access(
    session: SessionDep, current_user: CurrentUser, card_id: uuid.UUID
) -> Card:
    card = session.get(Card, card_id)
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")
    _get_audience_with_access(session, current_user, card.audience_id)
    return card


@router.get("/", response_model=CardsPublic)
def read_cards(
    session: SessionDep, current_user: CurrentUser, skip: int = 0, limit: int = 100
) -> Any:
    if current_user.is_superuser:
        count_statement = select(func.count()).select_from(Card)
        statement = select(Card).offset(skip).limit(limit)
    else:
        count_statement = (
            select(func.count())
            .select_from(Card)
            .join(Audience, Card.audience_id == Audience.id)
            .where(Audience.owner_id == current_user.id)
        )
        statement = (
            select(Card)
            .join(Audience, Card.audience_id == Audience.id)
            .where(Audience.owner_id == current_user.id)
            .offset(skip)
            .limit(limit)
        )

    count = session.exec(count_statement).one()
    cards = session.exec(statement).all()
    return CardsPublic(data=cards, count=count)


@router.get("/{id}", response_model=CardPublic)
def read_card(
    session: SessionDep, current_user: CurrentUser, id: uuid.UUID
) -> CardPublic:
    return _get_card_with_access(session, current_user, id)


@router.post("/", response_model=CardPublic)
def create_card(
    *, session: SessionDep, current_user: CurrentUser, card_in: CardCreate
) -> CardPublic:
    _get_audience_with_access(session, current_user, card_in.audience_id)
    card = Card.model_validate(card_in)
    session.add(card)
    session.commit()
    session.refresh(card)
    return card


@router.put("/{id}", response_model=CardPublic)
def update_card(
    *,
    session: SessionDep,
    current_user: CurrentUser,
    id: uuid.UUID,
    card_in: CardUpdate,
) -> CardPublic:
    card = _get_card_with_access(session, current_user, id)
    update_dict = card_in.model_dump(exclude_unset=True)
    if "audience_id" in update_dict:
        _get_audience_with_access(session, current_user, update_dict["audience_id"])
    card.sqlmodel_update(update_dict)
    session.add(card)
    session.commit()
    session.refresh(card)
    return card


@router.delete("/{id}")
def delete_card(
    session: SessionDep, current_user: CurrentUser, id: uuid.UUID
) -> Message:
    card = _get_card_with_access(session, current_user, id)
    session.delete(card)
    session.commit()
    return Message(message="Card deleted successfully")
