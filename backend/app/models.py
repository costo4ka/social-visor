import uuid

from pydantic import EmailStr
from sqlmodel import Field, Relationship, SQLModel


# Shared properties
class UserBase(SQLModel):
    email: EmailStr = Field(unique=True, index=True, max_length=255)
    is_active: bool = True
    is_superuser: bool = False
    full_name: str | None = Field(default=None, max_length=255)


# Properties to receive via API on creation
class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=40)


class UserRegister(SQLModel):
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=8, max_length=40)
    full_name: str | None = Field(default=None, max_length=255)


# Properties to receive via API on update, all are optional
class UserUpdate(UserBase):
    email: EmailStr | None = Field(default=None, max_length=255)  # type: ignore
    password: str | None = Field(default=None, min_length=8, max_length=40)


class UserUpdateMe(SQLModel):
    full_name: str | None = Field(default=None, max_length=255)
    email: EmailStr | None = Field(default=None, max_length=255)


class UpdatePassword(SQLModel):
    current_password: str = Field(min_length=8, max_length=40)
    new_password: str = Field(min_length=8, max_length=40)


# Database model, database table inferred from class name
class User(UserBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    hashed_password: str
    items: list["Item"] = Relationship(back_populates="owner", cascade_delete=True)
    audiences: list["Audience"] = Relationship(back_populates="owner", cascade_delete=True)
    hypotheses: list["Hypothesis"] = Relationship(
        back_populates="owner", cascade_delete=True
    )
    experiments: list["Experiment"] = Relationship(
        back_populates="owner", cascade_delete=True
    )


# Properties to return via API, id is always required
class UserPublic(UserBase):
    id: uuid.UUID


class UsersPublic(SQLModel):
    data: list[UserPublic]
    count: int


# Shared properties
class ItemBase(SQLModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=255)


# Properties to receive on item creation
class ItemCreate(ItemBase):
    pass


# Properties to receive on item update
class ItemUpdate(ItemBase):
    title: str | None = Field(default=None, min_length=1, max_length=255)  # type: ignore


# Database model, database table inferred from class name
class Item(ItemBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    title: str = Field(max_length=255)
    owner_id: uuid.UUID = Field(
        foreign_key="user.id", nullable=False, ondelete="CASCADE"
    )
    owner: User | None = Relationship(back_populates="items")


# Properties to return via API, id is always required
class ItemPublic(ItemBase):
    id: uuid.UUID
    owner_id: uuid.UUID


class ItemsPublic(SQLModel):
    data: list[ItemPublic]
    count: int


class AudienceBase(SQLModel):
    prompt: str = Field(min_length=1, max_length=2048)
    name: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1, max_length=1024)


class AudienceCreate(AudienceBase):
    pass


class AudienceUpdate(SQLModel):
    prompt: str | None = Field(default=None, min_length=1, max_length=2048)
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, min_length=1, max_length=1024)


class Audience(AudienceBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    owner_id: uuid.UUID = Field(
        foreign_key="user.id", nullable=False, ondelete="CASCADE"
    )
    owner: User | None = Relationship(back_populates="audiences")
    cards: list["Card"] = Relationship(back_populates="audience", cascade_delete=True)
    experiments: list["Experiment"] = Relationship(back_populates="audience")


class AudiencePublic(AudienceBase):
    id: uuid.UUID
    owner_id: uuid.UUID


class AudiencesPublic(SQLModel):
    data: list[AudiencePublic]
    count: int


class CardBase(SQLModel):
    prompt: str = Field(min_length=1, max_length=2048)


class CardCreate(CardBase):
    audience_id: uuid.UUID


class CardUpdate(SQLModel):
    prompt: str | None = Field(default=None, min_length=1, max_length=2048)
    audience_id: uuid.UUID | None = None


class Card(CardBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    audience_id: uuid.UUID = Field(
        foreign_key="audience.id", nullable=False, ondelete="CASCADE"
    )
    audience: Audience | None = Relationship(back_populates="cards")
    relationships: list["CardRelationship"] = Relationship(
        back_populates="card",
        sa_relationship_kwargs={"foreign_keys": "CardRelationship.card_id"},
        cascade_delete=True,
    )
    related_to: list["CardRelationship"] = Relationship(
        back_populates="related_card",
        sa_relationship_kwargs={"foreign_keys": "CardRelationship.related_card_id"},
    )


class CardPublic(CardBase):
    id: uuid.UUID
    audience_id: uuid.UUID


class CardsPublic(SQLModel):
    data: list[CardPublic]
    count: int


class CardRelationshipBase(SQLModel):
    coefficient: float


class CardRelationshipCreate(CardRelationshipBase):
    card_id: uuid.UUID
    related_card_id: uuid.UUID


class CardRelationshipUpdate(SQLModel):
    coefficient: float | None = None


class CardRelationship(CardRelationshipBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    card_id: uuid.UUID = Field(
        foreign_key="card.id", nullable=False, ondelete="CASCADE"
    )
    related_card_id: uuid.UUID = Field(
        foreign_key="card.id", nullable=False, ondelete="CASCADE"
    )
    card: Card | None = Relationship(
        back_populates="relationships",
        sa_relationship_kwargs={"foreign_keys": "CardRelationship.card_id"},
    )
    related_card: Card | None = Relationship(
        back_populates="related_to",
        sa_relationship_kwargs={"foreign_keys": "CardRelationship.related_card_id"},
    )


class CardRelationshipPublic(CardRelationshipBase):
    id: uuid.UUID
    card_id: uuid.UUID
    related_card_id: uuid.UUID


class CardRelationshipsPublic(SQLModel):
    data: list[CardRelationshipPublic]
    count: int


class HypothesisBase(SQLModel):
    text: str = Field(min_length=1, max_length=2048)
    source: str = Field(min_length=1, max_length=1024)


class HypothesisCreate(HypothesisBase):
    pass


class HypothesisUpdate(SQLModel):
    text: str | None = Field(default=None, min_length=1, max_length=2048)
    source: str | None = Field(default=None, min_length=1, max_length=1024)


class Hypothesis(HypothesisBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    owner_id: uuid.UUID = Field(
        foreign_key="user.id", nullable=False, ondelete="CASCADE"
    )
    owner: User | None = Relationship(back_populates="hypotheses")
    experiments: list["Experiment"] = Relationship(back_populates="hypothesis")


class HypothesisPublic(HypothesisBase):
    id: uuid.UUID
    owner_id: uuid.UUID


class HypothesesPublic(SQLModel):
    data: list[HypothesisPublic]
    count: int


class ExperimentBase(SQLModel):
    hypothesis_id: uuid.UUID = Field(
        foreign_key="hypothesis.id", nullable=False, ondelete="CASCADE"
    )
    audience_id: uuid.UUID = Field(
        foreign_key="audience.id", nullable=False, ondelete="CASCADE"
    )


class ExperimentCreate(ExperimentBase):
    pass


class ExperimentUpdate(SQLModel):
    hypothesis_id: uuid.UUID | None = None
    audience_id: uuid.UUID | None = None


class Experiment(ExperimentBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    owner_id: uuid.UUID = Field(
        foreign_key="user.id", nullable=False, ondelete="CASCADE"
    )
    owner: User | None = Relationship(back_populates="experiments")
    hypothesis: Hypothesis | None = Relationship(
        back_populates="experiments",
        sa_relationship_kwargs={"foreign_keys": "Experiment.hypothesis_id"},
    )
    audience: Audience | None = Relationship(
        back_populates="experiments",
        sa_relationship_kwargs={"foreign_keys": "Experiment.audience_id"},
    )


class ExperimentPublic(ExperimentBase):
    id: uuid.UUID
    owner_id: uuid.UUID


class ExperimentsPublic(SQLModel):
    data: list[ExperimentPublic]
    count: int


# Generic message
class Message(SQLModel):
    message: str


# JSON payload containing access token
class Token(SQLModel):
    access_token: str
    token_type: str = "bearer"


# Contents of JWT token
class TokenPayload(SQLModel):
    sub: str | None = None


class NewPassword(SQLModel):
    token: str
    new_password: str = Field(min_length=8, max_length=40)
