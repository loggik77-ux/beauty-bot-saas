import enum
from datetime import datetime
from typing import List, Dict, Optional

from pydantic import EmailStr
from sqlmodel import Field, JSON, Relationship, SQLModel
import uuid

# Shared properties
class UserBase(SQLModel):
    email: EmailStr = Field(unique=True, index=True, max_length=255)
    is_active: bool = True
    is_superuser: bool = False
    full_name: str | None = Field(default=None, max_length=255)


# Properties to receive via API on creation
class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=128)


class UserRegister(SQLModel):
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=255)


# Properties to receive via API on update, all are optional
class UserUpdate(UserBase):
    email: EmailStr | None = Field(default=None, max_length=255)  # type: ignore
    password: str | None = Field(default=None, min_length=8, max_length=128)


class UserUpdateMe(SQLModel):
    full_name: str | None = Field(default=None, max_length=255)
    email: EmailStr | None = Field(default=None, max_length=255)


class UpdatePassword(SQLModel):
    current_password: str = Field(min_length=8, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


# Database model, database table inferred from class name
class User(UserBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    hashed_password: str
    items: list["Item"] = Relationship(back_populates="owner", cascade_delete=True)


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
    new_password: str = Field(min_length=8, max_length=128)


#------------------------------------------------------------------------МОЕЕЕ

# Начинаем с перечислений, чтобы не было ошибок и кто-то фигню не скинул
# ============================== НАШИ ПЕРЕЧИСЛЕНИЯ ==============================
class AppointmentStatus(str, enum.Enum):
    confirmed = "confirmed"
    cancelled = "cancelled"
    completed = "completed"
    noshow = "noshow"


class ReminderType(str, enum.Enum):
    h24 = "24h"
    h1 = "1h"


class ReminderStatus(str, enum.Enum):
    pending = "pending"
    sent = "sent"
    failed = "failed"


# ============================== НАШИ МОДЕЛИ ==============================

class Salon(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=255, nullable=False)
    owner_tg_id: int = Field(index=True, unique=True, nullable=False)  # убрал Optional — владелец всегда есть
    address: Optional[str] = Field(default=None, max_length=255)

    working_hours: Dict[str, List[str]] = Field(
        default={
            "monday": ["10:00", "20:00"],
            "tuesday": ["10:00", "20:00"],
            "wednesday": ["10:00", "20:00"],
            "thursday": ["10:00", "20:00"],
            "friday": ["10:00", "21:00"],
            "saturday": ["10:00", "21:00"],
            "sunday": ["10:00", "18:00"],
        },
        sa_type=JSON,
    )

    services: List[Dict[str, object]] = Field(
        default=[
            {"name": "Маникюр", "duration_min": 60, "price": 2000},
            {"name": "Покрытие гель-лак", "duration_min": 90, "price": 2500},
            {"name": "Стрижка женская", "duration_min": 90, "price": 3000},
            {"name": "Стрижка мужская", "duration_min": 45, "price": 1500},
        ],
        sa_type=JSON,
    )


class Client(SQLModel, table=True):
    tg_id: int = Field(primary_key=True)  # убрал Optional — это PK
    name: Optional[str] = Field(default=None, max_length=255)
    phone: Optional[str] = Field(default=None, max_length=20)


class Appointment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    salon_id: int = Field(foreign_key="salon.id", index=True)
    client_tg_id: int = Field(foreign_key="client.tg_id", index=True)

    service_name: str = Field(max_length=255)
    start_at: datetime = Field(index=True)  # переименовал в start_at — стандарт
    end_at: datetime = Field()

    status: AppointmentStatus = Field(default=AppointmentStatus.confirmed)


class Reminder(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    appointment_id: int = Field(foreign_key="appointment.id", ondelete="CASCADE")
    client_tg_id: int = Field(index=True)

    remind_at: datetime = Field(index=True)
    type: ReminderType
    status: ReminderStatus = Field(default=ReminderStatus.pending)

    
class AppointmentCreate(SQLModel):
    salon_id: int
    client_tg_id: int
    service_name: str
    start_at: datetime
    duration_min: int = 60


class AppointmentPublic(Appointment):
    """Чтобы не отдавать внутренние поля (если будут)"""
    class Config:
        from_attributes = True