import uuid
from typing import Any

from fastapi import APIRouter, HTTPException
from sqlmodel import func, select

from app.api.deps import CurrentUser, SessionDep
from app.models import (
    Audience,
    Card,
    CardRelationship,
    CardRelationshipCreate,
    CardRelationshipPublic,
    CardRelationshipUpdate,
    CardRelationshipsPublic,
    Message,
)

router = APIRouter(prefix="/card-relationships", tags=["card-relationships"])


def _get_card_with_access(
    session: SessionDep, current_user: CurrentUser, card_id: uuid.UUID
) -> Card:
    card = session.get(Card, card_id)
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")
    audience = session.get(Audience, card.audience_id)
    if not audience:
        raise HTTPException(status_code=404, detail="Audience not found")
    if not current_user.is_superuser and audience.owner_id != current_user.id:
        raise HTTPException(status_code=400, detail="Not enough permissions")
    return card


def _get_relationship_with_access(
    session: SessionDep, current_user: CurrentUser, id: uuid.UUID
) -> CardRelationship:
    relationship = session.get(CardRelationship, id)
    if not relationship:
        raise HTTPException(status_code=404, detail="Card relationship not found")
    _get_card_with_access(session, current_user, relationship.card_id)
    return relationship


@router.get("/", response_model=CardRelationshipsPublic)
def read_relationships(
    session: SessionDep, current_user: CurrentUser, skip: int = 0, limit: int = 100
) -> Any:
    if current_user.is_superuser:
        count_statement = select(func.count()).select_from(CardRelationship)
        statement = select(CardRelationship).offset(skip).limit(limit)
    else:
        count_statement = (
            select(func.count())
            .select_from(CardRelationship)
            .join(Card, CardRelationship.card_id == Card.id)
            .join(Audience, Card.audience_id == Audience.id)
            .where(Audience.owner_id == current_user.id)
        )
        statement = (
            select(CardRelationship)
            .join(Card, CardRelationship.card_id == Card.id)
            .join(Audience, Card.audience_id == Audience.id)
            .where(Audience.owner_id == current_user.id)
            .offset(skip)
            .limit(limit)
        )

    count = session.exec(count_statement).one()
    relationships = session.exec(statement).all()
    return CardRelationshipsPublic(data=relationships, count=count)


@router.get("/{id}", response_model=CardRelationshipPublic)
def read_relationship(
    session: SessionDep, current_user: CurrentUser, id: uuid.UUID
) -> CardRelationshipPublic:
    return _get_relationship_with_access(session, current_user, id)


@router.post("/", response_model=CardRelationshipPublic)
def create_relationship(
    *,
    session: SessionDep,
    current_user: CurrentUser,
    relationship_in: CardRelationshipCreate,
) -> CardRelationshipPublic:
    if relationship_in.card_id == relationship_in.related_card_id:
        raise HTTPException(
            status_code=400, detail="Card cannot be related to itself"
        )
    _get_card_with_access(session, current_user, relationship_in.card_id)
    _get_card_with_access(session, current_user, relationship_in.related_card_id)
    relationship = CardRelationship.model_validate(relationship_in)
    session.add(relationship)
    session.commit()
    session.refresh(relationship)
    return relationship


@router.put("/{id}", response_model=CardRelationshipPublic)
def update_relationship(
    *,
    session: SessionDep,
    current_user: CurrentUser,
    id: uuid.UUID,
    relationship_in: CardRelationshipUpdate,
) -> CardRelationshipPublic:
    relationship = _get_relationship_with_access(session, current_user, id)
    update_dict = relationship_in.model_dump(exclude_unset=True)
    relationship.sqlmodel_update(update_dict)
    session.add(relationship)
    session.commit()
    session.refresh(relationship)
    return relationship


@router.delete("/{id}")
def delete_relationship(
    session: SessionDep, current_user: CurrentUser, id: uuid.UUID
) -> Message:
    relationship = _get_relationship_with_access(session, current_user, id)
    session.delete(relationship)
    session.commit()
    return Message(message="Card relationship deleted successfully")
