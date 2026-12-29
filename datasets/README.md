# Проверка распознавания марок · Артём, недели 3–4

## Состав

| Набор | Фото | Рамки класса stamp | Назначение |
|---|---:|---:|---|
| dataset_1_albums+sheets.zip | 41 | 467 | Аудит |
| dataset_2_albums+sheets.zip | 53 | 627 | Аудит и обучение контрольной модели на 42 фото |
| stress | 20 | 29 | Независимая проверка |

Всего 114 изображений, 1 123 рамки. Исходные ZIP остаются у владельца. Тестовые файлы взяты из внешних источников, совпадений SHA-256 между 114 фото нет. В stress/images лежат JPEG-превью с длинной стороной 256 пикселей. В stress/labels каждому фото соответствует одноимённый TXT с полями 0 cx cy width height в долях ширины и высоты. Источники и контрольные суммы записаны в stress/sources.csv. Часть ссылок ведёт на страницы подборок. Права на публичное распространение чужих снимков не проверены.

Рамки нанесены вручную по видимым границам, включая зубцовку. Поворот описан внешним прямоугольником. На конвертах учитываются и отчётливо различимые печатные знаки оплаты, в том числе справа на s08. Отдельно стоящие оттиски гашения не считаются марками. При низком разрешении границы приблизительны.

## Запуск в develop

Скопируйте папку stress из комплекта Артёма в datasets/ и файл yolov8_stamps.pt из приватного архива philatelist-ai-weeks-1-4-artifacts.zip в backend/app/ai/weights/. Веса и исходные снимки хранятся отдельно.

PowerShell из корня проекта, Python 3.11 или 3.12 в виртуальном окружении.

```powershell
python -m pip install -r backend/requirements.txt -r backend/requirements-ai.txt
python datasets/audit.py dataset_1_albums+sheets.zip dataset_2_albums+sheets.zip
$env:YOLO_WEIGHTS = (Resolve-Path .\backend\app\ai\weights\yolov8_stamps.pt).Path
Set-Location backend
python -m unittest discover -s tests -p test_artem_stress.py
python -m app.ai.stress_test ../datasets/stress ../results_igor
python -m app.ai.draw_frames ../datasets/stress/images/s06.jpg ../demo.png
```

Аудит запускается при наличии исходных архивов, сохраняет обзорные PNG в рабочем каталоге. Для теста на готовых весах архивы не требуются. SHA-256 весов из отчёта Игоря равен dc87811e62fd0f97760a9b9bf58c9ccf624c869933f1e59ed521d3a833db470f.

В каталоге результата создаются frames с рамками модели, detections.json с координатами и metrics.csv для Google Таблиц. Выберите «Файл → Импорт → Загрузить», укажите CSV и разделитель «запятая».
