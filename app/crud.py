from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, update
from sqlalchemy.orm import selectinload
from . import models, schemas
from typing import List, Optional
from datetime import datetime, timedelta, date


async def create_service_request(
        db: AsyncSession,
        request: schemas.ServiceRequestCreate
) -> models.ServiceRequest:
    db_request = models.ServiceRequest(
        client_name=request.client_name,
        service_type=request.service_type,
        description=request.description,
        scheduled_date=request.scheduled_date
    )
    db.add(db_request)
    await db.commit()
    await db.refresh(db_request)
    return db_request


async def get_service_requests(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        date_filter: Optional[date] = None,
        service_type: Optional[str] = None
) -> List[models.ServiceRequest]:
    query = select(models.ServiceRequest)

    if date_filter:
        # Фильтрация по дате (без времени)
        start_date = datetime.combine(date_filter, datetime.min.time())
        end_date = datetime.combine(date_filter, datetime.max.time())
        query = query.where(
            models.ServiceRequest.scheduled_date.between(start_date, end_date)
        )

    if service_type:
        query = query.where(models.ServiceRequest.service_type == service_type)

    query = query.order_by(models.ServiceRequest.scheduled_date.asc())
    query = query.offset(skip).limit(limit)

    result = await db.execute(query)
    return result.scalars().all()


async def get_service_request(
        db: AsyncSession,
        request_id: str
) -> Optional[models.ServiceRequest]:
    query = select(models.ServiceRequest).where(
        models.ServiceRequest.request_id == request_id
    )
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def update_service_request(
        db: AsyncSession,
        request_id: str,
        update_data: schemas.ServiceRequestUpdate
) -> Optional[models.ServiceRequest]:
    query = select(models.ServiceRequest).where(
        models.ServiceRequest.request_id == request_id
    )
    result = await db.execute(query)
    db_request = result.scalar_one_or_none()

    if not db_request:
        return None

    update_dict = update_data.model_dump(exclude_unset=True)

    if update_dict:
        for key, value in update_dict.items():
            setattr(db_request, key, value)

        await db.commit()
        await db.refresh(db_request)

    return db_request


async def delete_service_request(
        db: AsyncSession,
        request_id: str
) -> bool:
    query = delete(models.ServiceRequest).where(
        models.ServiceRequest.request_id == request_id
    )
    result = await db.execute(query)
    await db.commit()
    return result.rowcount > 0


async def reschedule_service_request(
        db: AsyncSession,
        request_id: str,
        new_date: datetime
) -> Optional[models.ServiceRequest]:
    query = select(models.ServiceRequest).where(
        models.ServiceRequest.request_id == request_id
    )
    result = await db.execute(query)
    db_request = result.scalar_one_or_none()

    if not db_request:
        return None

    db_request.scheduled_date = new_date
    await db.commit()
    await db.refresh(db_request)
    return db_request


async def get_todays_requests(db: AsyncSession) -> List[models.ServiceRequest]:
    today = datetime.now().date()
    start_date = datetime.combine(today, datetime.min.time())
    end_date = datetime.combine(today, datetime.max.time())

    query = select(models.ServiceRequest).where(
        models.ServiceRequest.scheduled_date.between(start_date, end_date)
    ).order_by(models.ServiceRequest.scheduled_date.asc())

    result = await db.execute(query)
    return result.scalars().all()


async def get_upcoming_requests(
        db: AsyncSession,
        days: int = 7
) -> List[models.ServiceRequest]:
    today = datetime.now()
    end_date = today + timedelta(days=days)

    query = select(models.ServiceRequest).where(
        models.ServiceRequest.scheduled_date.between(today, end_date)
    ).order_by(models.ServiceRequest.scheduled_date.asc())

    result = await db.execute(query)
    return result.scalars().all()