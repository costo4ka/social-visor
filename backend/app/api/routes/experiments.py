import uuid
from typing import Any

from fastapi import APIRouter, HTTPException
from sqlmodel import func, select

from app.api.deps import CurrentUser, SessionDep
from app.models import (
    Audience,
    Experiment,
    ExperimentCreate,
    ExperimentPublic,
    ExperimentUpdate,
    ExperimentsPublic,
    Hypothesis,
    Message,
)

router = APIRouter(prefix="/experiments", tags=["experiments"])


def _get_hypothesis_with_access(
    session: SessionDep, current_user: CurrentUser, hypothesis_id: uuid.UUID
) -> Hypothesis:
    hypothesis = session.get(Hypothesis, hypothesis_id)
    if not hypothesis:
        raise HTTPException(status_code=404, detail="Hypothesis not found")
    if not current_user.is_superuser and hypothesis.owner_id != current_user.id:
        raise HTTPException(status_code=400, detail="Not enough permissions")
    return hypothesis


def _get_audience_with_access(
    session: SessionDep, current_user: CurrentUser, audience_id: uuid.UUID
) -> Audience:
    audience = session.get(Audience, audience_id)
    if not audience:
        raise HTTPException(status_code=404, detail="Audience not found")
    if not current_user.is_superuser and audience.owner_id != current_user.id:
        raise HTTPException(status_code=400, detail="Not enough permissions")
    return audience


def _get_experiment_with_access(
    session: SessionDep, current_user: CurrentUser, id: uuid.UUID
) -> Experiment:
    experiment = session.get(Experiment, id)
    if not experiment:
        raise HTTPException(status_code=404, detail="Experiment not found")
    if not current_user.is_superuser and experiment.owner_id != current_user.id:
        raise HTTPException(status_code=400, detail="Not enough permissions")
    return experiment


@router.get("/", response_model=ExperimentsPublic)
def read_experiments(
    session: SessionDep, current_user: CurrentUser, skip: int = 0, limit: int = 100
) -> Any:
    if current_user.is_superuser:
        count_statement = select(func.count()).select_from(Experiment)
        statement = select(Experiment).offset(skip).limit(limit)
    else:
        count_statement = (
            select(func.count())
            .select_from(Experiment)
            .where(Experiment.owner_id == current_user.id)
        )
        statement = (
            select(Experiment)
            .where(Experiment.owner_id == current_user.id)
            .offset(skip)
            .limit(limit)
        )

    count = session.exec(count_statement).one()
    experiments = session.exec(statement).all()
    return ExperimentsPublic(data=experiments, count=count)


@router.get("/{id}", response_model=ExperimentPublic)
def read_experiment(
    session: SessionDep, current_user: CurrentUser, id: uuid.UUID
) -> ExperimentPublic:
    return _get_experiment_with_access(session, current_user, id)


@router.post("/", response_model=ExperimentPublic)
def create_experiment(
    *,
    session: SessionDep,
    current_user: CurrentUser,
    experiment_in: ExperimentCreate,
) -> ExperimentPublic:
    _get_hypothesis_with_access(session, current_user, experiment_in.hypothesis_id)
    _get_audience_with_access(session, current_user, experiment_in.audience_id)
    experiment = Experiment.model_validate(
        experiment_in, update={"owner_id": current_user.id}
    )
    session.add(experiment)
    session.commit()
    session.refresh(experiment)
    return experiment


@router.put("/{id}", response_model=ExperimentPublic)
def update_experiment(
    *,
    session: SessionDep,
    current_user: CurrentUser,
    id: uuid.UUID,
    experiment_in: ExperimentUpdate,
) -> ExperimentPublic:
    experiment = _get_experiment_with_access(session, current_user, id)
    update_dict = experiment_in.model_dump(exclude_unset=True)
    if "hypothesis_id" in update_dict:
        _get_hypothesis_with_access(session, current_user, update_dict["hypothesis_id"])
    if "audience_id" in update_dict:
        _get_audience_with_access(session, current_user, update_dict["audience_id"])
    experiment.sqlmodel_update(update_dict)
    session.add(experiment)
    session.commit()
    session.refresh(experiment)
    return experiment


@router.delete("/{id}")
def delete_experiment(
    session: SessionDep, current_user: CurrentUser, id: uuid.UUID
) -> Message:
    experiment = _get_experiment_with_access(session, current_user, id)
    session.delete(experiment)
    session.commit()
    return Message(message="Experiment deleted successfully")
