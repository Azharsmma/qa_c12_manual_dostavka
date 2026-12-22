"""Тесты клиента API курьеров: CRUD, валидация ответа и негативные сценарии."""

import os

import pytest
import requests
from dotenv import load_dotenv

from api_client import CourierAPIClient
from models import CourierModel

load_dotenv()


@pytest.fixture(scope="session")
def client():
    """Создаёт клиент API один раз на всю тестовую сессию."""
    base_url = os.getenv("API_BASE_URL", "http://127.0.0.1:5001/api")
    token = os.getenv("AUTH_TOKEN", "test_token_123")
    return CourierAPIClient(base_url, token)


@pytest.fixture
def new_courier_data():
    """Возвращает данные для создания курьера."""
    return {
        "first_name": "Мария",
        "last_name": "Сидорова",
        "phone": "+79997654321",
    }


@pytest.mark.usefixtures("fake_server")
class TestCourierClient:
    """Проверяет получение, создание, обновление и удаление курьера."""

    def test_get_courier_by_id(self, client):
        """Получает курьера, который уже есть на сервере."""
        courier = client.get_courier_by_id(1)
        validated = CourierModel(**courier)
        assert validated.id == 1, "Убедитесь, что получен курьер с id=1."
        assert validated.first_name == "Иван", (
            "Убедитесь, что API вернул правильное имя курьера."
        )

    def test_create_courier(self, client, new_courier_data):
        """Создаёт курьера с переданными данными."""
        result = client.create_courier(new_courier_data)
        validated = CourierModel(**result)
        assert validated.first_name == new_courier_data["first_name"], (
            "Убедитесь, что имя созданного курьера совпадает с переданным."
        )

    def test_update_courier(self, client, new_courier_data):
        """Обновляет имя созданного курьера."""
        # Arrange
        created = client.create_courier(new_courier_data)
        courier_id = created["id"]

        # Act
        updated = client.update_courier(courier_id, {"first_name": "Анна"})

        # Assert
        validated = CourierModel(**updated)
        assert validated.id == courier_id, "Убедитесь, что обновлён нужный курьер."
        assert validated.first_name == "Анна", (
            "Убедитесь, что имя курьера изменилось."
        )

    def test_get_nonexistent_courier_raises(self, client):
        """Ожидает HTTPError 404 при запросе несуществующего курьера."""
        with pytest.raises(requests.exceptions.HTTPError) as error:
            client.get_courier_by_id(99999)
        assert error.value.response.status_code == 404, (
            "Убедитесь, что API вернул 404 для несуществующего курьера."
        )

    def test_delete_courier(self, client):
        """Удаляет курьера и проверяет, что он больше не находится."""
        result = client.delete_courier(2)
        assert result == {"status": "deleted"}, (
            "Убедитесь, что API подтвердил удаление курьера."
        )

        with pytest.raises(requests.exceptions.HTTPError) as error:
            client.get_courier_by_id(2)
        assert error.value.response.status_code == 404, (
            "Убедитесь, что после удаления курьер не находится."
        )

    def test_create_courier_without_first_name_raises(self, client):
        """Ожидает HTTPError 400 при создании курьера без first_name."""
        data = {"last_name": "Сидорова", "phone": "+79997654321"}
        with pytest.raises(requests.exceptions.HTTPError) as error:
            client.create_courier(data)
        assert error.value.response.status_code == 400, (
            "Убедитесь, что API вернул 400 без обязательного поля."
        )

    def test_update_nonexistent_courier_raises(self, client):
        """Ожидает HTTPError 404 при обновлении несуществующего курьера."""
        with pytest.raises(requests.exceptions.HTTPError) as error:
            client.update_courier(99999, {"first_name": "Анна"})
        assert error.value.response.status_code == 404, (
            "Убедитесь, что API вернул 404 для несуществующего курьера."
        )
