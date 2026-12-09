import pytest
from unittest.mock import MagicMock, patch

from app.ai.detector import detect_stamps


def test_detect_stamps_with_empty_result():
    """Тест детекции при отсутствии марок (пустой ответ от YOLO)."""
    # Когда модели нет или изображение пустое, должно возвращать пустой список
    result = detect_stamps("nonexistent_image.jpg")
    assert result == []


def test_detect_stamps_with_detections():
    """Тест детекции с найденными марками."""
    # Создаем мок-объект, который имитирует результат работы YOLO
    mock_box = MagicMock()
    mock_box.xyxy = [[10.0, 20.0, 110.0, 140.0]]
    mock_box.conf = [0.95]
    
    mock_result = MagicMock()
    mock_result.boxes = [mock_box]
    
    with patch("app.ai.detector.YOLO") as mock_yolo_class:
        mock_instance = MagicMock()
        mock_instance.return_value = mock_result
        mock_yolo_class.return_value = mock_instance
        
        # Мокаем вызов модели, чтобы не нуждаться в весах
        with patch.object(mock_instance, "__call__", return_value=mock_result):
            result = detect_stamps("test_image.jpg")
            
            # Должен вернуться список с одной детекцией
            assert len(result) == 1
            assert result[0]["bbox"] == [10.0, 20.0, 110.0, 140.0]
            assert result[0]["confidence"] == 0.95


def test_detect_stamps_with_full_info():
    """Тест детекции с полной информацией о марке."""
    mock_box = MagicMock()
    mock_box.xyxy = [[10.0, 20.0, 110.0, 140.0]]
    mock_box.conf = [0.95]
    mock_box.stamp_id = "test-stamp-1"
    mock_box.name = "Тестовая марка"
    mock_box.price = 250.5
    mock_box.country = "Россия"
    mock_box.year = 1990
    
    mock_result = MagicMock()
    mock_result.boxes = [mock_box]
    
    with patch("app.ai.detector.YOLO") as mock_yolo_class:
        mock_instance = MagicMock()
        mock_instance.return_value = mock_result
        mock_yolo_class.return_value = mock_instance
        
        with patch.object(mock_instance, "__call__", return_value=mock_result):
            result = detect_stamps("test_image.jpg")
            
            assert len(result) == 1
            assert result[0]["stamp_id"] == "test-stamp-1"
            assert result[0]["name"] == "Тестовая марка"
            assert result[0]["price"] == 250.5
            assert result[0]["country"] == "Россия"
            assert result[0]["year"] == 1990