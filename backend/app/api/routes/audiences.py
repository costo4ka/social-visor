import uuid
from typing import Any

from fastapi import APIRouter, HTTPException
from sqlmodel import func, select

from app.api.deps import CurrentUser, SessionDep
from app.models import (
    Audience,
    AudienceCreate,
    AudiencePublic,
    AudienceUpdate,
    AudiencesPublic,
    Message,
)

router = APIRouter(prefix="/audiences", tags=["audiences"])


@router.get("/", response_model=AudiencesPublic)
def read_audiences(
    session: SessionDep, current_user: CurrentUser, skip: int = 0, limit: int = 100
) -> Any:
    if current_user.is_superuser:
        count_statement = select(func.count()).select_from(Audience)
        statement = select(Audience).offset(skip).limit(limit)
    else:
        count_statement = (
            select(func.count())
            .select_from(Audience)
            .where(Audience.owner_id == current_user.id)
        )
        statement = (
            select(Audience)
            .where(Audience.owner_id == current_user.id)
            .offset(skip)
            .limit(limit)
        )

    count = session.exec(count_statement).one()
    audiences = session.exec(statement).all()
    return AudiencesPublic(data=audiences, count=count)


@router.get("/{id}", response_model=AudiencePublic)
def read_audience(
    session: SessionDep, current_user: CurrentUser, id: uuid.UUID
) -> AudiencePublic:
    audience = session.get(Audience, id)
    if not audience:
        raise HTTPException(status_code=404, detail="Audience not found")
    if not current_user.is_superuser and audience.owner_id != current_user.id:
        raise HTTPException(status_code=400, detail="Not enough permissions")
    return audience


@router.post("/", response_model=AudiencePublic)
def create_audience(
    *, session: SessionDep, current_user: CurrentUser, audience_in: AudienceCreate
) -> AudiencePublic:
    audience = Audience.model_validate(
        audience_in, update={"owner_id": current_user.id}
    )
    session.add(audience)
    session.commit()
    session.refresh(audience)
    return audience


@router.put("/{id}", response_model=AudiencePublic)
def update_audience(
    *,
    session: SessionDep,
    current_user: CurrentUser,
    id: uuid.UUID,
    audience_in: AudienceUpdate,
) -> AudiencePublic:
    audience = session.get(Audience, id)
    if not audience:
        raise HTTPException(status_code=404, detail="Audience not found")
    if not current_user.is_superuser and audience.owner_id != current_user.id:
        raise HTTPException(status_code=400, detail="Not enough permissions")
    update_dict = audience_in.model_dump(exclude_unset=True)
    audience.sqlmodel_update(update_dict)
    session.add(audience)
    session.commit()
    session.refresh(audience)
    return audience


@router.delete("/{id}")
def delete_audience(
    session: SessionDep, current_user: CurrentUser, id: uuid.UUID
) -> Message:
    audience = session.get(Audience, id)
    if not audience:
        raise HTTPException(status_code=404, detail="Audience not found")
    if not current_user.is_superuser and audience.owner_id != current_user.id:
        raise HTTPException(status_code=400, detail="Not enough permissions")
    session.delete(audience)
    session.commit()
    return Message(message="Audience deleted successfully")
