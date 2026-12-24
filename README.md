# База знаний 3GPP

**260 спецификаций · 780 PDF · 3 редакции каждого TS**. Документы можно читать сразу или подключить локальный поиск с ответами на русском языке и ссылками на источники.

[Каталог CSV](3GPP_Specs/report.csv) · [Схема архитектуры](3GPP_Overall_Architecture_and_Specifications.jpg) · [Настройка сети и моделей](KB_Platform/SETUP_GUIDE.md) · [Результаты пилота](KB_Platform/PILOT_REPORT.md)

## 1. Скачать и открыть архив

Понадобится Git и около 2 ГБ для рабочей копии с историей. Команды рассчитаны на Windows PowerShell.

```powershell
git clone https://github.com/mega66613132-glitch/BZ.git
Set-Location BZ
Start-Process .\3GPP_Specs\report.html
```

В таблице найдите номер TS и нажмите на версию. Ссылки открывают локальные PDF. Для чтения документов на этом можно остановиться.

## 2. Проверить выбор документов

Установите Python 3.11 или 3.12. В корне проекта выполните команды ниже.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe KB_Platform\upload_specs.py --all-latest --dry-run
```

Ожидаемая последняя строка — `260 files; no network writes`. Загрузчик выбирает максимальную версию каждого TS на диске. Новые публикации ETSI при этом не проверяются.

## 3. Запустить локальный поиск

1. Установите Docker Desktop с Linux-контейнерами и LM Studio. Образы и модели загружаются отдельно.
2. В LM Studio загрузите модели чата `qwen/qwen3.5-9b` и эмбеддингов `text-embedding-bge-m3`. Запустите локальный API на порту 1234. При отключённой авторизации проверьте идентификаторы командой `(Invoke-RestMethod http://localhost:1234/v1/models).data.id`.
3. Запустите Docker Desktop. По умолчанию порт 8080 публикуется на всех интерфейсах. Для работы только на своём ПК [ограничьте привязку порта](KB_Platform/SETUP_GUIDE.md#доступ-из-своей-сети) до запуска. Там же описана настройка доступа для коллег.
4. Из корня проекта выполните команды ниже.

```powershell
Set-Location KB_Platform
..\.venv\Scripts\python.exe init_env.py
docker compose config --quiet
docker compose up -d
docker compose ps
```

Скрипт создаёт `.env` с индивидуальными паролями один раз. Сохраните его вместе с резервной копией томов Docker. Если службы ещё запускаются, повторите `docker compose ps` через несколько минут. При ошибке посмотрите `docker compose logs --tail 80`.

## 4. Загрузить пять документов и проверить ответы

Оставайтесь в папке `KB_Platform`.

1. Откройте [RAGFlow](http://localhost:8080), зарегистрируйтесь и проверьте обе модели через Test. Из контейнера используется адрес `http://host.docker.internal:1234/v1`.
2. Создайте набор **3GPP Latest** с BGE-M3 и шаблоном General / Naive. В профиле создайте API-ключ. Скопируйте ID набора из настроек или URL. См. [подробные параметры и инструкцию для ассистента](KB_Platform/SETUP_GUIDE.md).
3. Создайте файл загрузчика и замените в нём оба значения `replace-me`. Сохраните и закройте файл.

```powershell
if (!(Test-Path uploader.env)) { Copy-Item .env.example uploader.env }
notepad uploader.env
```

4. Проверьте список, затем отправьте пять документов в очередь разбора.

```powershell
..\.venv\Scripts\python.exe upload_specs.py --pilot --dry-run
..\.venv\Scripts\python.exe upload_specs.py --pilot
```

5. Дождитесь статуса COMPLETED у всех пяти документов. Создайте чат с этим набором и включите цитирование. Спросите «Чем отличаются Local TLLI и Foreign TLLI по битам 31 и 30?» и сверьте ответ с таблицей в PDF. После проверки загрузите остальные TS.

```powershell
..\.venv\Scripts\python.exe upload_specs.py --all-latest
```

Загрузчик пропускает TS, если в наборе уже есть любая его редакция. При сбое разбора запустите Parse вручную. Для перехода на новые редакции создайте отдельный набор и переключите чат после проверки.

Для остановки выполните `docker compose stop`, для повторного запуска — `docker compose up -d`. Не удаляйте тома с данными.

## 5. Обновить архив с ETSI

Этот шаг необязателен. Начните из корня проекта. Скрипты перезаписывают каталог и отчёты, старые PDF остаются на диске.

```powershell
Set-Location 3GPP_Specs
..\.venv\Scripts\python.exe catalog.py
..\.venv\Scripts\python.exe fetch.py
..\.venv\Scripts\python.exe report.py
Get-Content audit.json
Start-Process .\report.html
```

Список номеров хранится в `specs.txt`. Проверьте статусы в отчёте и ошибки в `files.jsonl`. Пустой массив `[]` в `audit.json` означает, что проверка PDF по каталогу не обнаружила ошибок. Ссылки на первоисточники приведены в [каталоге](3GPP_Specs/report.csv). Права на документы и схему сохраняются за их правообладателями.
