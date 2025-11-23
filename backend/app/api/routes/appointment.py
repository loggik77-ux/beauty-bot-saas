from datetime import date, datetime
from typing import Any, List

from fastapi import APIRouter, HTTPException
from sqlmodel import select

from app import crud
from app.api.deps import SessionDep
from app.models import (
    Appointment,
    AppointmentCreate,
    AppointmentStatus,
)

router = APIRouter(prefix="/appointments", tags=["appointments"])


@router.post("/", response_model=Appointment, status_code=201)
def create_appointment(
    appointment: AppointmentCreate,
    session: SessionDep,
) -> Any:
    """
    Create new appointment.
    """
    try:
        return crud.create_appointment(session=session, appointment_in=appointment)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/free-slots/", response_model=List[datetime])
def free_slots(
    salon_id: int,
    date: str,
    session: SessionDep,
    duration_min: int = 60,
) -> Any:
    """
    Get free time slots for a salon on a specific date.
    """
    try:
        target_date = date.fromisoformat(date)
    except ValueError:
        raise HTTPException(400, "Формат даты: YYYY-MM-DD")

    slots = crud.get_free_slots(
        session=session,
        salon_id=salon_id,
        date=target_date,
        duration_min=duration_min,
    )
    return slots

@router.get("/my/", response_model=List[Appointment])
def my_appointments(
    client_tg_id: int,
    session: SessionDep,
) -> Any:
    """
    Get all appointments for a specific client (excluding cancelled).
    """
    statement = (
        select(Appointment)
        .where(
            Appointment.client_tg_id == client_tg_id,
            Appointment.status != AppointmentStatus.cancelled,
        )
        .order_by(Appointment.start_at.desc())
    )

    appointments = session.exec(statement).all()
    return appointments


@router.patch("/{appointment_id}/cancel", response_model=Appointment)
def cancel_appointment(
    appointment_id: int,
    client_tg_id: int,
    session: SessionDep,
) -> Any:
    """
    Cancel an appointment. Only the owner of the appointment can cancel it.
    """
    appointment = session.get(Appointment, appointment_id)
    if not appointment:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    if appointment.client_tg_id != client_tg_id:
        raise HTTPException(status_code=403, detail="Это не твоя запись")

    appointment.status = AppointmentStatus.cancelled
    session.add(appointment)
    session.commit()
    session.refresh(appointment)
    return appointment