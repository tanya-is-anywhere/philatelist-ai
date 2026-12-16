# Отчёт по проекту «ФилателистAI» — состояние на 16.12.2026

**Команда:** Татьяна (TeamLead / PM & Frontend), Виктория (Backend), Демид (Backend QA & БД), Артём (AI Data), Игорь (AI/ML)

**Цель отчёта:** зафиксировать фактическое состояние MVP по итогам недель 1–4, показать реальный вклад участников, обозначить незакрытые задачи и риски.

## Содержание

- [1. Сводка по направлениям](#1-сводка-по-направлениям)
- [2. Frontend и TeamLead — Татьяна](#2-frontend-и-teamlead--татьяна)
  - [Что сделано](#что-сделано)
  - [Что осталось / в работе](#что-осталось--в-работе)
  - [Скриншоты — Татьяна](#скриншоты--татьяна-teamlead--pm--frontend-developer--uxui)
- [3. Backend — Виктория](#3-backend--виктория)
  - [Что сделано](#что-сделано-1)
  - [Что осталось / в работе](#что-осталось--в-работе-1)
  - [Скриншоты (что приложить)](#скриншоты-что-приложить)
- [4. Backend QA и БД — Демид](#4-backend-qa-и-бд--демид)
  - [Что сделано](#что-сделано-2)
  - [Что осталось / оговорки](#что-осталось--оговорки)
  - [Скриншоты (что приложить)](#скриншоты-что-приложить-1)
- [5. AI Data — Артём](#5-ai-data--артём)
  - [Что сделано](#что-сделано-3)
  - [Что осталось](#что-осталось)
  - [Скриншоты (что приложить)](#скриншоты-что-приложить-2)
- [6. AI/ML — Игорь](#6-aiml--игорь)
  - [Текущий статус](#текущий-статус)
  - [Что нужно для завершения](#что-нужно-для-завершения)
  - [Скриншоты (что приложить)](#скриншоты-что-приложить-3)
- [7. Итоги и риски](#7-итоги-и-риски)
- [8. Ссылки на code-review и планы](#8-ссылки-на-code-review-и-планы)

**Ссылки:**
- [Репозиторий](https://github.com/tanya-is-anywhere/philatelist-ai)
- [Ветка develop](https://github.com/tanya-is-anywhere/philatelist-ai/tree/develop)
- [Журнал и планы](https://github.com/tanya-is-anywhere/philatelist-ai/tree/docs/journal)
- Code-review: 
  - [journal/code_review_week_1.md](https://github.com/tanya-is-anywhere/philatelist-ai/blob/docs/journal/code_review/code_review_week_1.md)
  - [journal/code_review_week_2.md](https://github.com/tanya-is-anywhere/philatelist-ai/blob/docs/journal/code_review/code_review_week_2.md)
  - [journal/code_review_week_3.md](https://github.com/tanya-is-anywhere/philatelist-ai/blob/docs/journal/code_review/code_review_week_3.md)
  - [journal/code_review_week_4.md](https://github.com/tanya-is-anywhere/philatelist-ai/blob/docs/journal/code_review/code_review_week_4.md)

---

## 1. Сводка по направлениям

| Направление | Ответственный | Статус | Кратко |
|---|---|---|---|
| Frontend + TeamLead | Татьяна | Готово (высокая готовность) | Роутинг, UI-кит, все страницы, тёмная тема, FSD-бочки, интеграция с API, коллекция, рамки, автообновление JWT, сброс пароля (UI) |
| Backend | Виктория | Готово (ядро MVP) | JWT/refresh, CSRF, hCaptcha, `/users/me`, `/stamps` с фильтрами, `/collection` CRUD, `/recognize`, 26 тестов, сервисы, глобальные ошибки |
| Backend QA и БД | Демид | Частично / с оговорками | DBeaver, парсер, черновик seed, проверка таблиц, Swagger; финальные тесты/эндпоинты — версия Виктории, PR Демида не слит |
| AI Data | Артём | Частично | Собран и размечен датасет (93 фото, 2 батча, YOLO); стресс-датасет, тесты модели, README — не выполнены |
| AI/ML | Игорь | Не готово | `detector.py` — адаптер без весов; `embedder.py`, `vector_search.py` пустые; обучение YOLO и пайплайн не выполнены |

---

## 2. Frontend и TeamLead — Татьяна

### Что сделано
- Настроен Vite + React + TS, роутинг, `MainLayout`, защищённые переходы.
- UI-кит в осенней стилистике: `Button`, `Input`, `Spinner`, `Modal`.
- Сверстаны страницы: лендинг, вход/регистрация, инструкция, загрузка, результаты, коллекция, профиль, настройки, сброс пароля.
- Тёмная тема v1: `variables.css`, `[data-theme="dark"]`, ~90 хардкодов заменены на токены, текстуры консолидированы, шапка и лендинг исправлены.
- SVG-иконки вместо эмодзи, `Icon` с `currentColor`.
- FSD: заполнены публичные `index.ts`, заменены глубокие импорты.
- Интеграция с бэкендом: `axiosInstance` с интерсепторами, авто-refresh (`refreshPromise`, skip-list, фолбэк на logout), реальные `/login`, `/register`, `/recognize`, `/collection`, `/users/me`.
- Коллекция: `useCollection`, `RemoveFromCollectionBtn`, `CollectionPage` (загрузка/ошибка/пусто), `CollectionStats`.
- Рамки: `bboxToPercentRect`, `ImageWithBboxes`, обновлённый `ResultsPanel`, модалка `SingleStampView`.
- Сборка зелёная (`npm run build`), исправлены TS-ошибки (`verbatimModuleSyntax`, `getErrorMessage`).
- Проведены код-ревью PR Виктории и полезных частей Демида, обновлена документация в `docs`, подготовлен сценарий демо.

### Что осталось / в работе
- `POST /collection` с фронта даёт 422 — требуется согласовать payload/схему.
- Каталог/поиск на фронте требуют проверки на живых данных.
- Отдельные визуальные баги тёмной темы: цвета кнопок.
- Синхронизация `user` в `/login` (убрать `temp-id`).
- Подключение logout и password-reset к реальным эндпоинтам (после Виктории).
- Финальная полировка UX/UI, адаптив, состояния.

### Скриншоты — Татьяна (TeamLead / PM & Frontend Developer & UX/UI)

![Лендинг, светлая тема](images/frontend/landing_light.png)
*Рис. 1. Лендинг в светлой теме — Татьяна.*

![Страница входа, светлая тема](images/frontend/auth_light.png)
*Рис. 2. Страница входа (форма авторизации) в светлой теме — Татьяна.*

![Страница регистрации, светлая тема](images/frontend/register_light.png)
*Рис. 3. Страница регистрации в светлой теме — Татьяна.*

![Сброс пароля, светлая тема](images/frontend/drop_password_light.png)
*Рис. 4. Страница сброса пароля в светлой теме — Татьяна.*

![Инструкция, светлая тема](images/frontend/instructions_light.png)
*Рис. 5. Страница инструкции с тремя шагами в светлой теме — Татьяна.*

![Экран загрузки, светлая тема](images/frontend/upload_light.png)
*Рис. 6. Экран загрузки (Dropzone) в светлой теме — Татьяна.*

![Экран загрузки с выбранной маркой](images/frontend/upload_with_mark_light.png)
*Рис. 7. Экран загрузки с выбранным изображением марки (превью) в светлой теме — Татьяна.*

![Результат распознавания одной марки](images/frontend/results_one_mark_light.png)
*Рис. 8. Экран результатов распознавания (одна марка) в светлой теме — Татьяна.*

![Моя коллекция, светлая тема](images/frontend/collection_light.png)
*Рис. 9. Страница «Моя коллекция» в светлой теме — Татьяна.*

![Профиль пользователя, светлая тема](images/frontend/profile_light.png)
*Рис. 10. Страница профиля пользователя в светлой теме — Татьяна.*

![Настройки, светлая тема](images/frontend/settings_light.png)
*Рис. 11. Страница настроек (переключатель темы) в светлой теме — Татьяна.*

![Лендинг, тёмная тема](images/frontend/landing_dark.png)
*Рис. 12. Лендинг в тёмной теме — Татьяна.*

![Страница входа, тёмная тема](images/frontend/auth_dark.png)
*Рис. 13. Страница входа (форма авторизации) в тёмной теме — Татьяна.*

![Страница регистрации, тёмная тема](images/frontend/register_dark.png)
*Рис. 14. Страница регистрации в тёмной теме — Татьяна.*

![Сброс пароля, тёмная тема](images/frontend/drop_password_dark.png)
*Рис. 15. Страница сброса пароля в тёмной теме — Татьяна.*

![Инструкция, тёмная тема](images/frontend/instructions_dark.png)
*Рис. 16. Страница инструкции с тремя шагами в тёмной теме — Татьяна.*

![Экран загрузки, тёмная тема](images/frontend/upload_dark.png)
*Рис. 17. Экран загрузки (Dropzone) в тёмной теме — Татьяна.*

![Экран загрузки с выбранной маркой, тёмная тема](images/frontend/upload_with_mark_dark.png)
*Рис. 18. Экран загрузки с выбранным изображением марки (превью) в тёмной теме — Татьяна.*

![Результат распознавания одной марки, тёмная тема](images/frontend/results_one_mark_dark.png)
*Рис. 19. Экран результатов распознавания (одна марка) в тёмной теме — Татьяна.*

![Моя коллекция, тёмная тема](images/frontend/collection_dark.png)
*Рис. 20. Страница «Моя коллекция» в тёмной теме — Татьяна.*

![Профиль пользователя, тёмная тема](images/frontend/profile_dark.png)
*Рис. 21. Страница профиля пользователя в тёмной теме — Татьяна.*

![Настройки, тёмная тема](images/frontend/settings_dark.png)
*Рис. 22. Страница настроек (переключатель темы) в тёмной теме — Татьяна.*
---

## 3. Backend — Виктория

### Что сделано
- Alembic, таблицы `users`, `refresh_sessions`, `stamps`, `collections`.
- JWT: access/refresh, хеширование bcrypt, ротация refresh, reuse detection.
- `/register`, `/login`, `/refresh`, `/csrf`; дубли под `/api/v1/auth/*`.
- CSRF middleware (double-submit cookie, Bearer skip), hCaptcha-сервис и проверка в `/login`.
- `users.py` + `user_service.py`: `GET /users/me`.
- `stamps.py` + `stamp_service.py`: `GET /stamps` (поиск, фильтры, сортировка, пагинация), `GET /stamps/{id}`.
- `collection.py`: `POST/GET/DELETE /collection` с `get_current_user`.
- `recognize.py` + `ai_service.py`: загрузка файла, нормализация ответа ИИ, пустой ответ с сообщением.
- Глобальные обработчики ошибок, логирование, `main.py` с роутерами и статикой `/uploads`.
- 26 тестов на in-memory SQLite; `pytest` зелёный; миграции и индексы проверены.
- Исправлены блокеры: `Float/Text` в `models.py` откачены, `alembic.ini` без пароля, `Stamp.collections` восстановлена.

### Что осталось / в работе
- Сброс пароля (`/password-reset`, `/password-reset/confirm`), logout, rate limiting.
- Синхронизация `/login` (`user` в `TokenResponse` или `/users/me`).
- `collection_service.py`, пагинация/сортировка коллекции.
- Инфраструктура `embedding` (колонка, миграция, схема/сервис).
- CORS/лимиты загрузки в настройках, защита `/recognize` (если нужно), N+1 в коллекции, Swagger-auth, парсер цены с пробелами, секреты по умолчанию, решение по `/uploads`.

### Скриншоты (что приложить)
1. Swagger: список эндпоинтов.
2. Swagger: `/health` → `database: connected`.
3. Swagger: `/register` 201, `/login` 200, `/refresh` 200, reuse 401.
4. Swagger: `/users/me` 200 и 401 без токена.
5. Swagger: `/stamps` с фильтрами/сортировкой/пагинацией; `/stamps/{id}` 200/404.
6. Swagger: `/collection` POST 201/409/404, GET, DELETE.
7. Swagger: `/recognize` 200/400/empty-state.
8. `pytest` — зелёный вывод (26+ passed).
9. DBeaver: таблицы, `SELECT COUNT(*) FROM stamps;`.
10. DBeaver: индексы `ix_stamps_price`, `ix_stamps_name`, `ix_users_email`.
11. `alembic current`, `alembic check`, `alembic upgrade head`.
12. `backend/logs/app.log` — фрагмент.

![Swagger: список эндпоинтов](images/backend/swagger_endpoints.png)
*Рис. 23. Swagger: общий список эндпоинтов API — Виктория.*

![Swagger: /health](images/backend/swagger_health.png)
*Рис. 24. Swagger: `/health`, база данных подключена — Виктория.*

![Swagger: авторизация](images/backend/swagger_auth.png)
*Рис. 25. Swagger: `/register`, `/login`, `/refresh` и проверка повторного refresh — Виктория.*

![Swagger: /users/me](images/backend/swagger_users_me.png)
*Рис. 26. Swagger: `/users/me` с токеном и без токена — Виктория.*

![Swagger: каталог марок](images/backend/swagger_stamps.png)
*Рис. 27. Swagger: `/stamps` с фильтрами, сортировкой и пагинацией; `/stamps/{id}` — Виктория.*

![Swagger: коллекция](images/backend/swagger_collection.png)
*Рис. 28. Swagger: `POST/GET/DELETE /collection` — Виктория.*

![Swagger: распознавание](images/backend/swagger_recognize.png)
*Рис. 29. Swagger: `/recognize`, успешный ответ и пустое состояние — Виктория.*

![Swagger: logout и сброс пароля](images/backend/swagger_new_auth.png)
*Рис. 30. Swagger: logout и password-reset (если реализованы) — Виктория.*

![pytest: бэкенд-тесты зелёные](images/backend/pytest.png)
*Рис. 31. Результат `pytest` по бэкенд-тестам — Виктория.*

---

## 4. Backend QA и БД — Демид

### Что сделано
- DBeaver, подключение к БД, проверка таблиц.
- Парсер `parser.py`, черновик `seed_db.py` (требует исправления путей/цен), проверка Swagger, тесты (частично).
- В `develop` полезные части перенесены через отдельный PR: парсер, seed, logger, миграция индекса, `index=True` у `price`.

### Что осталось / оговорки
- Полный PR Демида не слит из-за конфликтов и старых версий файлов.
- Финальные тесты каталога/коллекции/recognize, SQL-аудит, проверка логов, `/uploads` — не закрыты или закрыты частично.
- Требуется систематизировать тесты и проверить данные после seed.

### Скриншоты (что приложить)
1. DBeaver: таблицы `users`, `refresh_sessions`, `stamps`, `collections`.
2. SQL: `COUNT(*)`, дубли/сироты/NULL (если проверялись).
3. Swagger E2E: register → login → users/me → stamps → collection → recognize.
4. `pytest` — результат.
5. `backend/logs/app.log` — фрагмент.
6. `/uploads`: пример файла и URL.

![pytest: полный вывод QA](images/qa/pytest_full.png)
*Рис. 32. QA: полный вывод `pytest` — Демид.*

![Swagger E2E: цепочка запросов](images/qa/swagger_e2e.png)
*Рис. 33. QA: Swagger E2E — register → login → `/users/me` → `/stamps` → `/collection` → `/recognize` — Демид.*

![Ошибка 422 на /collection](images/qa/collection_422.png)
*Рис. 34. QA: `POST /collection` с payload фронта — статус 422 и причина — Демид.*

![DBeaver: таблицы БД](images/qa/dbeaver_tables.png)
*Рис. 35. DBeaver: таблицы `users`, `refresh_sessions`, `stamps`, `collections` — Демид.*

![DBeaver: количество марок](images/qa/dbeaver_stamps_count.png)
*Рис. 36. DBeaver: `SELECT COUNT(*) FROM stamps;` — Демид.*

![DBeaver: индексы](images/qa/dbeaver_indexes.png)
*Рис. 37. DBeaver: индексы `ix_stamps_price`, `ix_stamps_name`, `ix_users_email` — Демид.*

![SQL-аудит БД](images/qa/sql_audit.png)
*Рис. 38. QA: SQL-аудит — count, дубли, сироты, NULL — Демид.*

![Индексы и ограничения](images/qa/indexes_constraints.png)
*Рис. 39. QA: индексы и уникальные ограничения БД — Демид.*

![Alembic QA](images/qa/alembic_qa.png)
*Рис. 40. QA: проверка Alembic и миграций (`current`, `check`, `upgrade head`) — Демид.*

![Лог приложения](images/qa/app_log.png)
*Рис. 41. Фрагмент `backend/logs/app.log` — Демид.*

![Логи и ошибки QA](images/qa/app_log_qa.png)
*Рис. 42. QA: фрагмент `app.log` с ошибками/исключениями — Демид.*

![Проверка /uploads](images/qa/uploads_example.png)
*Рис. 43. QA: пример сохранённого файла и его URL в `/uploads` — Демид.*

![QA-чек-лист и баг-репорты](images/qa/qa_checklist.png)
*Рис. 44. QA: чек-лист ручного тестирования и баг-репорты — Демид.*

---

## 5. AI Data — Артём

### Что сделано
- Собраны и размечены 2 батча: 41 + 52 = 93 фото, формат YOLO, переданы Игорю.
- Зарегистрирован CVAT, создан проект, загружены и размечены изображения.
- Экспорт датасета в YOLO.

### Что осталось
- Стресс-датасет (20 сложных фото).
- Тестирование обученной модели, таблица метрик, анализ ошибок.
- Скрипт визуализации `draw_frames.py`, обновление `datasets/README.md`, проверка разметки, финальный аудит.

### Скриншоты (что приложить)
1. Структура папок с изображениями и `.txt`.
2. Пример `.txt`-разметки.
3. Пример изображения.
4. CVAT: процесс разметки.
5. Экспорт YOLO (архив/папки `images`, `labels`).
6. Итоговое количество фото (93).

![Структура датасета](images/ai_data/dataset_structure.png)
*Рис. 45. AI Data: структура папок с изображениями и `.txt`-описаниями — Артём.*

![Пример .txt-описания](images/ai_data/txt_example.png)
*Рис. 46. AI Data: пример `.txt`-описания марки — Артём.*

![Пример изображения марки](images/ai_data/stamp_image_example.png)
*Рис. 47. AI Data: пример изображения марки — Артём.*

![Вывод скрипта обработки](images/ai_data/script_output.png)
*Рис. 48. AI Data: вывод скрипта — найдено/обработано/пропуски — Артём.*

![Количество эмбеддингов в БД](images/ai_data/db_embeddings_count.png)
*Рис. 49. AI Data: SQL-проверка `embedding IS NOT NULL` — Артём.*

![Пример записи с вектором](images/ai_data/embedding_record_example.png)
*Рис. 50. AI Data: пример записи марки с вектором в БД — Артём.*

![pytest AI Data](images/ai_data/pytest_ai_data.png)
*Рис. 51. AI Data: результат `pytest` по AI Data-задачам (если добавлены тесты) — Артём.*

---

## 6. AI/ML — Игорь

### Текущий статус
- В `app/ai/` есть только адаптер `detector.py`: читает `YOLO_WEIGHTS`, загружает YOLO, возвращает `bbox`/`confidence` (и опциональные поля). Весов нет — детектор возвращает пустой список.
- `embedder.py` и `vector_search.py` пустые.
- Обучение YOLOv8, метрики, веса, векторный поиск, пайплайн — не выполнены.

### Что нужно для завершения
- Получить датасет, обучить YOLOv8, положить веса в `backend/app/ai/weights/`, прописать `YOLO_WEIGHTS`.
- Реализовать `embedder.py` (или согласовать с Артёмом) и `vector_search.py`.
- Собрать пайплайн «детекция → эмбеддинг → поиск» и проверить `/recognize`.

### Скриншоты (что приложить)
- Если задач выполнено нет — скриншоты не прикладываются; в отчёте честно фиксируется статус «не выполнено» и что именно нужно для завершения.

![Датасет и data.yaml](images/ai_ml/dataset_yaml.png)
*Рис. 52. AI/ML: структура датасета и `data.yaml` — Игорь.*

![Метрики обучения YOLOv8](images/ai_ml/training_metrics.png)
*Рис. 53. AI/ML: лог обучения и метрики YOLOv8 — Игорь.*

![Визуализация предсказаний](images/ai_ml/predictions_visual.png)
*Рис. 54. AI/ML: визуализация предсказаний на тестовых фото — Игорь.*

![Файл весов](images/ai_ml/weights_file.png)
*Рис. 55. AI/ML: файл весов в `backend/app/ai/weights/` — Игорь.*

![Вывод detect_stamps](images/ai_ml/detect_stamps_output.png)
*Рис. 56. AI/ML: результат `detect_stamps` на реальном фото — Игорь.*

![Пример vector_search](images/ai_ml/vector_search_example.png)
*Рис. 57. AI/ML: пример поиска по вектору (top-K и score) — Игорь.*

![E2E /recognize](images/ai_ml/recognize_e2e_json.png)
*Рис. 58. AI/ML: E2E `/recognize` — JSON с `stamp_id`, `name`, `price` — Игорь.*

![PR AI/ML](images/ai_ml/pr_ai_ml.png)
*Рис. 59. AI/ML: Pull Request с изменениями и отчётом — Игорь.*

---

## 7. Итоги и риски

### Фактическое состояние
- **Frontend:** высокий уровень готовности; остались точечные баги и интеграция новых auth-эндпоинтов.
- **Backend:** ядро MVP готово (auth, каталог, коллекция, recognize, тесты); остались улучшения и инфраструктура под эмбеддинги.
- **AI Data:** датасет 93 фото готов; тестирование/стресс-датасет не выполнены.
- **AI/ML:** критически не готово (0%): нет весов, `embedder.py`, `vector_search.py`, пайплайна.
- **QA/БД:** частично; финальные тесты и аудит требуют закрытия.

### Ключевые риски
- AI-блок блокирует полноценное распознавание и оценку марок.
- `POST /collection` с фронта — 422, требуется согласование контракта.
- Часть тестов и QA-проверок не закрыта.
- Нужно проверить стабильность на живых данных после seed.

### Что осталось до MVP
1. Исправить 422 на `/collection` и проверить цикл «каталог → коллекция».
2. Подключить каталог/поиск на фронте.
3. Довести тёмную тему (шапка, кнопки, подписи).
4. Синхронизировать `user`/logout/password-reset.
5. Закрыть AI-блок: обучение YOLO, веса, `embedder.py`, `vector_search.py`, пайплайн.
6. Закрыть QA: тесты коллекции/recognize/parser, SQL-аудит, Swagger E2E.
7. Провести E2E и подготовить демо.

---

## 8. Ссылки на code-review и планы

- Code-review недели 1: `journal/code_review_week_1.md`
- Code-review недели 2: `journal/code_review_week_2.md`
- Code-review недели 3: `journal/code_review_week_3.md`
- Code-review недели 4: `journal/code_review_week_4.md`
- Планы недели 5 (текущая неделя, пока не выполнялись): №16 — Татьяна, №17 — Виктория, №18 — Демид, №19 — Игорь, №20 — Артём.