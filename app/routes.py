from fastapi import APIRouter, Depends, HTTPException, Query, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date
from typing import List, Optional
import json

from . import crud, schemas, models
from .database import get_db
from fastapi.templating import Jinja2Templates

router = APIRouter()
templates = Jinja2Templates(directory="templates")


# API endpoints
@router.post("/api/requests/", response_model=schemas.ServiceRequestResponse)
async def create_request(
        request: schemas.ServiceRequestCreate,
        db: AsyncSession = Depends(get_db)
):
    """Создать новую заявку"""
    return await crud.create_service_request(db=db, request=request)


@router.get("/api/requests/", response_model=List[schemas.ServiceRequestResponse])
async def read_requests(
        skip: int = Query(0, ge=0),
        limit: int = Query(100, ge=1, le=500),
        date_filter: Optional[date] = None,
        service_type: Optional[str] = None,
        db: AsyncSession = Depends(get_db)
):
    """Получить список заявок с фильтрацией"""
    return await crud.get_service_requests(
        db=db,
        skip=skip,
        limit=limit,
        date_filter=date_filter,
        service_type=service_type
    )


@router.get("/api/requests/{request_id}", response_model=schemas.ServiceRequestResponse)
async def read_request(
        request_id: str,
        db: AsyncSession = Depends(get_db)
):
    """Получить заявку по ID"""
    db_request = await crud.get_service_request(db=db, request_id=request_id)
    if not db_request:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    return db_request


@router.put("/api/requests/{request_id}", response_model=schemas.ServiceRequestResponse)
async def update_request(
        request_id: str,
        request: schemas.ServiceRequestUpdate,
        db: AsyncSession = Depends(get_db)
):
    """Обновить заявку"""
    db_request = await crud.update_service_request(db=db, request_id=request_id, update_data=request)
    if not db_request:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    return db_request


@router.delete("/api/requests/{request_id}")
async def delete_request(
        request_id: str,
        db: AsyncSession = Depends(get_db)
):
    """Удалить заявку"""
    success = await crud.delete_service_request(db=db, request_id=request_id)
    if not success:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    return {"message": "Заявка удалена"}


@router.patch("/api/requests/{request_id}/reschedule")
async def reschedule_request(
        request_id: str,
        reschedule: schemas.ServiceRequestReschedule,
        db: AsyncSession = Depends(get_db)
):
    """Перенести заявку на другую дату"""
    db_request = await crud.reschedule_service_request(
        db=db,
        request_id=request_id,
        new_date=reschedule.new_date
    )
    if not db_request:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    return db_request


@router.get("/api/requests/today/", response_model=List[schemas.ServiceRequestResponse])
async def read_todays_requests(db: AsyncSession = Depends(get_db)):
    """Получить заявки на сегодня"""
    return await crud.get_todays_requests(db=db)


@router.get("/api/requests/upcoming/", response_model=List[schemas.ServiceRequestResponse])
async def read_upcoming_requests(
        days: int = Query(7, ge=1, le=30),
        db: AsyncSession = Depends(get_db)
):
    """Получить предстоящие заявки"""
    return await crud.get_upcoming_requests(db=db, days=days)


# Frontend routes
@router.get("/", response_class=HTMLResponse)
async def read_root(request: Request, db: AsyncSession = Depends(get_db)):
    """Главная страница с заявками"""
    service_type = request.query_params.get("service_type")
    date_filter = request.query_params.get("date")

    parsed_date = None
    if date_filter:
        try:
            parsed_date = datetime.strptime(date_filter, "%Y-%m-%d").date()
        except ValueError:
            parsed_date = None

    requests = await crud.get_service_requests(
        db=db,
        date_filter=parsed_date,
        service_type=service_type
    )

    # Получаем уникальные типы услуг для фильтра
    all_requests = await crud.get_service_requests(db=db, limit=1000)
    service_types = list(set([req.service_type for req in all_requests]))

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "service_requests": requests,
            "service_types": service_types,
            "selected_service_type": service_type,
            "selected_date": date_filter
        }
    )


@router.post("/requests/", response_class=RedirectResponse)
async def create_request_form(
        client_name: str = Form(...),
        service_type: str = Form(...),
        description: str = Form(None),
        scheduled_date: str = Form(...),
        db: AsyncSession = Depends(get_db)
):
    """Создать заявку через форму"""
    try:
        scheduled_datetime = datetime.fromisoformat(scheduled_date.replace('Z', '+00:00'))
    except ValueError:
        try:
            scheduled_datetime = datetime.strptime(scheduled_date, "%Y-%m-%dT%H:%M")
        except ValueError:
            scheduled_datetime = datetime.strptime(scheduled_date, "%Y-%m-%d")

    request_data = schemas.ServiceRequestCreate(
        client_name=client_name,
        service_type=service_type,
        description=description,
        scheduled_date=scheduled_datetime
    )

    await crud.create_service_request(db=db, request=request_data)
    return RedirectResponse("/", status_code=303)


@router.post("/requests/{request_id}/delete")
async def delete_request_form(
        request_id: str,
        db: AsyncSession = Depends(get_db)
):
    """Удалить заявку через форму"""
    await crud.delete_service_request(db=db, request_id=request_id)
    return RedirectResponse("/", status_code=303)


@router.post("/requests/{request_id}/reschedule")
async def reschedule_request_form(
        request_id: str,
        new_date: str = Form(...),
        db: AsyncSession = Depends(get_db)
):
    """Перенести заявку через форму"""
    try:
        new_datetime = datetime.fromisoformat(new_date.replace('Z', '+00:00'))
    except ValueError:
        new_datetime = datetime.strptime(new_date, "%Y-%m-%dT%H:%M")

    await crud.reschedule_service_request(
        db=db,
        request_id=request_id,
        new_date=new_datetime
    )
    return RedirectResponse("/", status_code=303)