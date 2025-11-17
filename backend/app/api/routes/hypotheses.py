import uuid
from typing import Any

from fastapi import APIRouter, HTTPException
from sqlmodel import func, select

from app.api.deps import CurrentUser, SessionDep
from app.models import (
    HypothesesPublic,
    Hypothesis,
    HypothesisCreate,
    HypothesisPublic,
    HypothesisUpdate,
    Message,
)

router = APIRouter(prefix="/hypotheses", tags=["hypotheses"])


@router.get("/", response_model=HypothesesPublic)
def read_hypotheses(
    session: SessionDep, current_user: CurrentUser, skip: int = 0, limit: int = 100
) -> Any:
    if current_user.is_superuser:
        count_statement = select(func.count()).select_from(Hypothesis)
        statement = select(Hypothesis).offset(skip).limit(limit)
    else:
        count_statement = (
            select(func.count())
            .select_from(Hypothesis)
            .where(Hypothesis.owner_id == current_user.id)
        )
        statement = (
            select(Hypothesis)
            .where(Hypothesis.owner_id == current_user.id)
            .offset(skip)
            .limit(limit)
        )
    count = session.exec(count_statement).one()
    hypotheses = session.exec(statement).all()
    return HypothesesPublic(data=hypotheses, count=count)


@router.get("/{id}", response_model=HypothesisPublic)
def read_hypothesis(
    session: SessionDep, current_user: CurrentUser, id: uuid.UUID
) -> HypothesisPublic:
    hypothesis = session.get(Hypothesis, id)
    if not hypothesis:
        raise HTTPException(status_code=404, detail="Hypothesis not found")
    if not current_user.is_superuser and hypothesis.owner_id != current_user.id:
        raise HTTPException(status_code=400, detail="Not enough permissions")
    return hypothesis


@router.post("/", response_model=HypothesisPublic)
def create_hypothesis(
    *, session: SessionDep, current_user: CurrentUser, hypothesis_in: HypothesisCreate
) -> HypothesisPublic:
    hypothesis = Hypothesis.model_validate(
        hypothesis_in, update={"owner_id": current_user.id}
    )
    session.add(hypothesis)
    session.commit()
    session.refresh(hypothesis)
    return hypothesis


@router.put("/{id}", response_model=HypothesisPublic)
def update_hypothesis(
    *,
    session: SessionDep,
    current_user: CurrentUser,
    id: uuid.UUID,
    hypothesis_in: HypothesisUpdate,
) -> HypothesisPublic:
    hypothesis = session.get(Hypothesis, id)
    if not hypothesis:
        raise HTTPException(status_code=404, detail="Hypothesis not found")
    if not current_user.is_superuser and hypothesis.owner_id != current_user.id:
        raise HTTPException(status_code=400, detail="Not enough permissions")
    update_dict = hypothesis_in.model_dump(exclude_unset=True)
    hypothesis.sqlmodel_update(update_dict)
    session.add(hypothesis)
    session.commit()
    session.refresh(hypothesis)
    return hypothesis


@router.delete("/{id}")
def delete_hypothesis(
    session: SessionDep, current_user: CurrentUser, id: uuid.UUID
) -> Message:
    hypothesis = session.get(Hypothesis, id)
    if not hypothesis:
        raise HTTPException(status_code=404, detail="Hypothesis not found")
    if not current_user.is_superuser and hypothesis.owner_id != current_user.id:
        raise HTTPException(status_code=400, detail="Not enough permissions")
    session.delete(hypothesis)
    session.commit()
    return Message(message="Hypothesis deleted successfully")
