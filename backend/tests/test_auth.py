from fastapi.testclient import TestClient
from app.main import app

# Создаем тестовый клиент на основе нашего приложения
client = TestClient(app)

def test_health_check():
    # Отправляем GET запрос на эндпоинт /health
    response = client.get("/health")
    
    # Проверяем, что статус ответа 200 (OK)
    assert response.status_code == 200
    
    # Проверяем, что тело ответа содержит статус "ok" 
    # (если в твоем проекте возвращается другая структура, например {"status": "healthy"}, 
    # то поправь "ok" на нужное значение)
    assert response.json()["status"] == "ok"