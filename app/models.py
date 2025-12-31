from sqlalchemy import Column, Integer, String, DateTime, Text
from .database import Base
from datetime import datetime
import uuid


def generate_uuid():
    return str(uuid.uuid4())


class ServiceRequest(Base):
    __tablename__ = "service_requests"

    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(String(36), unique=True, index=True, default=generate_uuid)
    client_name = Column(String(100), nullable=False)
    service_type = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    scheduled_date = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    status = Column(String(20), default="pending")  # pending, confirmed, completed, cancelled

    def to_dict(self):
        return {
            "id": self.id,
            "request_id": self.request_id,
            "client_name": self.client_name,
            "service_type": self.service_type,
            "description": self.description,
            "scheduled_date": self.scheduled_date.isoformat(),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "status": self.status
        }