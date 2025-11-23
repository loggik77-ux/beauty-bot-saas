import uuid
from typing import Any

from sqlmodel import Session, select

from app.core.security import get_password_hash, verify_password
from app.models import Item, ItemCreate, User, UserCreate, UserUpdate


def create_user(*, session: Session, user_create: UserCreate) -> User:
    db_obj = User.model_validate(
        user_create, update={"hashed_password": get_password_hash(user_create.password)}
    )
    session.add(db_obj)
    session.commit()
    session.refresh(db_obj)
    return db_obj


def update_user(*, session: Session, db_user: User, user_in: UserUpdate) -> Any:
    user_data = user_in.model_dump(exclude_unset=True)
    extra_data = {}
    if "password" in user_data:
        password = user_data["password"]
        hashed_password = get_password_hash(password)
        extra_data["hashed_password"] = hashed_password
    db_user.sqlmodel_update(user_data, update=extra_data)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


def get_user_by_email(*, session: Session, email: str) -> User | None:
    statement = select(User).where(User.email == email)
    session_user = session.exec(statement).first()
    return session_user


def authenticate(*, session: Session, email: str, password: str) -> User | None:
    db_user = get_user_by_email(session=session, email=email)
    if not db_user:
        return None
    if not verify_password(password, db_user.hashed_password):
        return None
    return db_user


def create_item(*, session: Session, item_in: ItemCreate, owner_id: uuid.UUID) -> Item:
    db_item = Item.model_validate(item_in, update={"owner_id": owner_id})
    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item


# ==== ДОБАВЛЯЕМ СЮДА В КОНЕЦ app/crud.py =========================

from datetime import datetime, timedelta, date
from typing import List

from app.models import (
    Appointment,
    AppointmentCreate,
    AppointmentStatus,
    Client,
    Reminder,
    ReminderStatus,
    ReminderType,
    Salon,
)


def get_free_slots(
    *, session: Session, salon_id: int, date: date, duration_min: int = 60
) -> List[datetime]:
    """Возвращает список свободных datetime на указанную дату"""
    salon = session.get(Salon, salon_id)  # Получаем салон по ID
    if not salon:
        return []  # Если салона нет, возвращаем пустой список

    weekday = date.strftime("%A").lower()  # Получаем день недели
    if weekday not in salon.working_hours:
        return []  # Если день недели не в рабочих часах, возвращаем пустой список

    open_str, close_str = salon.working_hours[weekday]  # Получаем начало и конец рабочего дня
    day_start = datetime.combine(
        date, datetime.strptime(open_str, "%H:%M").time()
    )  # Получаем начало рабочего дня
    day_end = datetime.combine(
        date, datetime.strptime(close_str, "%H:%M").time()
    )  # Получаем конец рабочего дня

    # Все НЕотменённые записи на этот день
    statement = select(Appointment).where(  # Получаем все записи на этот день
        Appointment.salon_id == salon_id,
        Appointment.start_at
        >= day_start,  # Время начала встречи больше или равно началу рабочего дня
        Appointment.start_at < day_end,  # Время начала встречи меньше конца рабочего дня
        Appointment.status != AppointmentStatus.cancelled,  # Статус встречи не отменён
    )
    busy = session.exec(statement).all()  # Получаем все записи на этот день
    # Генерируем слоты
    current = day_start  # Начало рабочего дня
    step = timedelta(minutes=30)  # Шаг 30 минут
    duration = timedelta(minutes=duration_min)  # Длительность встречи
    free: List[datetime] = []  # Список свободных времени
    while current + duration <= day_end:
        slot_end = current + duration  # Конец слота
        if not any(
            not (slot_end <= b.start_at or current >= b.end_at)  # Встреча не пересекается с другими встречами
            for b in busy
        ):
            free.append(current)  # Добавляем слот в список свободных времени
        current += step  # Переходим к следующему слоту
    return free  # Возвращаем список свободных времени


def create_appointment(
    *, session: Session, appointment_in: AppointmentCreate
) -> Appointment:
    """Создаёт запись + два напоминания в одной транзакции (100% надёжно)"""
    # 1. Клиент — создаём, если нет
    client = session.get(Client, appointment_in.client_tg_id)
    if not client:
        client = Client(tg_id=appointment_in.client_tg_id)  # name необязательное поле
        session.add(client)
        session.flush()  # Получаем ID клиента

    # 2. Проверка свободного времени
    free = get_free_slots(
        session=session,
        salon_id=appointment_in.salon_id,
        date=appointment_in.start_at.date(),
        duration_min=appointment_in.duration_min,
    )
    if appointment_in.start_at not in free:
        raise ValueError(
            "Это время уже занято или вне рабочих часов"
        )  # Если время уже занято или вне рабочих часов, выбрасываем ошибку

    # 3. Создаём запись
    db_appointment = Appointment.model_validate(
        appointment_in,  # Создаём запись
        update={
            "end_at": appointment_in.start_at
            + timedelta(minutes=appointment_in.duration_min),
            "status": AppointmentStatus.confirmed,
        },
    )
    session.add(db_appointment)
    session.flush()  # получаем id

    # 4. Два напоминания — в той же транзакции!
    session.add_all(
        [
            Reminder(
                appointment_id=db_appointment.id,
                client_tg_id=appointment_in.client_tg_id,
                remind_at=appointment_in.start_at - timedelta(hours=24),
                type=ReminderType.h24,
            ),
            Reminder(
                appointment_id=db_appointment.id,
                client_tg_id=appointment_in.client_tg_id,
                remind_at=appointment_in.start_at - timedelta(hours=1),
                type=ReminderType.h1,
            ),
        ]
    )

    session.commit()
    session.refresh(db_appointment)
    return db_appointment