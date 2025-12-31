from pydantic import BaseModel, Field, validator
from datetime import datetime, date
from typing import Optional


class ServiceRequestBase(BaseModel):
    client_name: str = Field(..., min_length=2, max_length=100)
    service_type: str = Field(..., min_length=2, max_length=100)
    description: Optional[str] = None
    scheduled_date: datetime

    @validator('scheduled_date')
    def validate_future_date(cls, v):
        if v < datetime.now():
            raise ValueError('Дата должна быть в будущем')
        return v


class ServiceRequestCreate(ServiceRequestBase):
    pass


class ServiceRequestUpdate(BaseModel):
    client_name: Optional[str] = Field(None, min_length=2, max_length=100)
    service_type: Optional[str] = Field(None, min_length=2, max_length=100)
    description: Optional[str] = None
    scheduled_date: Optional[datetime] = None
    status: Optional[str] = Field(None, pattern="^(pending|confirmed|completed|cancelled)$")

    @validator('scheduled_date')
    def validate_future_date(cls, v):
        if v and v < datetime.now():
            raise ValueError('Дата должна быть в будущем')
        return v


class ServiceRequestReschedule(BaseModel):
    new_date: datetime

    @validator('new_date')
    def validate_future_date(cls, v):
        if v < datetime.now():
            raise ValueError('Новая дата должна быть в будущем')
        return v


class ServiceRequestResponse(ServiceRequestBase):
    id: int
    request_id: str
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True