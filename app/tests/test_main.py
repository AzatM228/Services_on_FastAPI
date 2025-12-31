import pytest
import sys
import os
from datetime import datetime, timedelta

# Добавляем путь к приложению
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.schemas import ServiceRequestCreate, ServiceRequestReschedule


def test_schema_validation():
    """Тест валидации Pydantic моделей"""
    # Корректные данные
    request = ServiceRequestCreate(
        client_name="Тест Клиент",
        service_type="Маникюр",
        description="Тестовая услуга",
        scheduled_date=datetime.now() + timedelta(days=1)
    )

    assert request.client_name == "Тест Клиент"
    assert request.service_type == "Маникюр"

    # Неправильная дата (в прошлом)
    with pytest.raises(ValueError) as exc_info:
        ServiceRequestCreate(
            client_name="Тест",
            service_type="Услуга",
            scheduled_date=datetime.now() - timedelta(days=1)
        )
    assert "Дата должна быть в будущем" in str(exc_info.value)


def test_reschedule_schema():
    """Тест схемы переноса заявки"""
    # Корректная дата
    reschedule = ServiceRequestReschedule(
        new_date=datetime.now() + timedelta(days=2)
    )
    assert reschedule.new_date > datetime.now()

    # Дата в прошлом должна вызвать ошибку
    with pytest.raises(ValueError) as exc_info:
        ServiceRequestReschedule(
            new_date=datetime.now() - timedelta(days=1)
        )
    assert "Новая дата должна быть в будущем" in str(exc_info.value)


def test_field_validation():
    """Тест валидации полей"""
    # Слишком короткое имя
    with pytest.raises(ValueError):
        ServiceRequestCreate(
            client_name="A",  # слишком короткое
            service_type="Маникюр",
            scheduled_date=datetime.now() + timedelta(days=1)
        )

    # Слишком длинное имя (если есть ограничение)
    # с длинным именем тест пропустим, так как ограничение 100 символов

    print("✓ Все простые тесты пройдены")


if __name__ == "__main__":
    test_schema_validation()
    test_reschedule_schema()
    test_field_validation()
    print("\n✅ Все тесты успешно пройдены!")