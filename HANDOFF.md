# HANDOFF — состояние проекта local-agentic-platform

> Документ передачи контекста между агентами. Читать вместе с `ROADMAP.md` и `README.md`.
> Дата: 2027-01-01 (обновлён: этап 3.5 закрыт — 9 абстракций в `agents/core/`, коммиты 2e49ed0 и 67ea958 запушены; следующий этап — R0 Harness Research). Репозиторий: https://github.com/AMTagirov/local-agentic-platform (public, ветка `main`).

## Что за проект

Личная **Local Agentic AI Platform** — не витрина, а ежедневный рабочий инструмент: локальная альтернатива ChatGPT.
Долгосрочное позиционирование: **Resource-Aware Adaptive Agent Harness for Local LLMs** — три цели одновременно:
глубокое понимание устройства современных Agent Harness, быстрое портфолио для Junior AI/LLM/Agentic/ML Engineer
и исследовательская платформа для экспериментальной оптимизации локальных LLM. Прикладная цель сохранена.
Пользователь (GitHub: **AMTagirov**) строит её сам; ассистент даёт инструкции, направление и ревьюит код.
**Ключевое правило работы:** код пользователь пишет руками, агент — служебные скрипты и ревью.

## Железо и рантайм

- ASUS ROG Scar 18 2025: **RTX 5080 Laptop (16 ГБ видеопамяти, чип Blackwell), 32 ГБ оперативной памяти**, Windows 11 нативно.
- LLM: **Qwen4-35B-A3B (NVFP4, файл ~34 ГБ)** через **Basalt** (локальная программа запуска модели, `basalt serve`).
  - API уже работает: `http://localhost:8080/v1/models`, модель `Qwen4-35B-A3B`, `n_ctx=65536`, текст + картинки.
  - OpenAI- и Anthropic-совместимый API из коробки; внутри — ускоренное предположение следующих токенов (MTP + два модели-помощника).
  - Модель: `jesdga/Qwen4-35B-A3B-Basalt` на HuggingFace. NVFP4 требует Basalt ≥ 0.7.0.
- UI: **Cherry Studio** (свой UI не строим — это решение принято).
- Контекст n_ctx 65536 при 16 GB VRAM — KV-cache и длина контекста темы Фазы 5.

## Ключевые решения (не переобосновывать без новых данных)

1. **Windows нативно, без WSL** — Basalt работает под CUDA нативно, NTFS-доступ, нет Linux-only зависимостей в фазах 0–4. Docker Desktop — для инфраструктуры (Qdrant, позже Langfuse/Postgres).
2. **Cherry Studio = интерфейс** — экономия 3–4 недель.
3. **Не писать агентный фреймворк с нуля** — **LangGraph** (решение уточнено 2026-12-17,
   вместо «LangGraph или Pydantic-AI»). Обоснование vs Pydantic-AI — `docs/ORCHESTRATOR_DESIGN.md`, раздел 2.
4. **Свои Resource Manager / Task Scheduler / ресурсный Task Router не нужны** — Basalt сам управляет VRAM/RAM. Всё это → roadmap v2 (Фаза 6).
   ⚠️ Не путать с TaskRouter оркестратора (маршрутизация запросов direct/rag/agent) — он входит в план v0.2.
5. MCP-серверы: **Python + официальный SDK `mcp`** (FastMCP), транспорт stdio.
6. **Бенчмарк `benchmarks/baseline_bench.py` — эталон**: те же промпты/параметры во всех замерах, менять только сравниваемый параметр, ≥2 прогона, в отчёт — среднее.
7. Каждая фаза = законченный продукт; можно остановиться в любой точке.
8. **Последовательное выполнение multi-agent**: одна модель в VRAM (16 ГБ), параллелизм только после замеров и подтверждённой выгоды.
9. **Standalone harness** (решение 2026-12-21): агентный цикл, состояние, контекст, инструменты, память, RAG, политики и логирование — под управлением платформы; Cherry Studio — заменяемый клиент (критерий: работа через CLI/API при выключенной Cherry Studio).
10. **Evaluation first** (решение 2026-12-21): аппаратура оценки (задачи, метрики, baseline) развивается вместе с harness; EventLogger JSONL — с v0.1; Langfuse — потребитель тех же событий, логгер не переписываем.
11. **gateway/ = доступ к harness**, не прокси непосредственно в Basalt; OpenAI-compatible API — для совместимости с Cherry Studio; агентный цикл не дублируется между клиентом и платформой.
12. **Multi-Agent — экспериментальная ветка**, не обязательный этап; последовательное выполнение на одной модели — базовый вариант.
13. **Явных ретраев в v0.1 нет** (решение 31.12.2026): DoD v0.1 их не требует; агентный цикл сам даёт
    повтор — модель видит текст ошибки и может заново вызвать инструмент (предел — max_iterations=8).
    ExecutionPolicy ограничивается `is_tool_allowed`; явная политика повторов — зона v0.3 (Verifier).

## План релизов (переработан 2026-12-21)

Дизайн компонентов и каталог E1–E9: `docs/ORCHESTRATOR_DESIGN.md`; дизайн оценки:
`docs/EVALUATION_DESIGN.md`; аудит фреймворков: `docs/BUILD_VS_BUY_AUDIT.md`.
Порядок, сроки и DoD: `ROADMAP.md`, разделы 6 и 8. Кратко:

- **Сделано (этап 3.5, закрыт 2027-01-01):** 9 абстракций в `agents/core/` — interfaces.py (7 ABC),
  models.py, state.py, context.py; langgraph 1.3.5 проверен живым импортом на Python 3.14.5;
  коммиты 2e49ed0 и 67ea958 запушены.
- **R0 Harness Research (≤ 25 ч, time-boxed):** ограниченный Build vs Buy аудит (Deep Agents,
  LangGraph, LangChain, Pi, Pydantic AI, OpenCode, Qwen Code) + учебный Minimal Agent Loop,
  изолированный от основного runtime.
- **R1 Evaluation Baseline (~20–33 ч):** 15–20 тестовых задач, раннер, метрики, baseline-прогоны
  (Direct LLM, Minimal Loop, Cherry Studio + Basalt).
- **v0.1 Standalone Agent Harness (~54–76 ч):** граф LangGraph, MCP-клиент через официальный SDK,
  Memory + RAG, EventLogger, CLI + минимальный FastAPI, тесты ядра, начальные эксперименты.
  После v0.1 проект готов к использованию в резюме.
- **v0.2 Model-Aware Adaptive (~52–76 ч):** Model Profiles, Task Router, адаптивный контекст,
  Verifier, ablation study.
- **v0.3 ML-Based (~40–62 ч):** роутер на CatBoost/LightGBM, learning curves, калибровка.
- **v0.4 Resource-Aware / v0.5 Energy-Aware (P2):** исследовательские компоненты.
- **Multi-Agent** — экспериментальная ветка после v0.1.
- Оценка до v0.1: ~99–145 ч (ROADMAP, раздел 8); сценарии 20/40 ч/нед и 8 ч/день.

## Структура репо

```
local-agentic-platform/
├── ROADMAP.md          ← фазы 0–5, сроки, критерии готовности (читать обязательно)
├── HANDOFF.md          ← этот файл
├── benchmarks/         ← baseline_bench.py + результаты
├── memory/             ← MEMORY.md — runtime-файл памяти; вне git с 31.12.2026 (git rm --cached + .gitignore)
├── mcp/                ← filesystem-server, shell-server, memory-server, search-kb-server
├── rag/                ← Фаза 3: docker-compose (Qdrant) + services/, core/, config/ (перенос из local-rag-project)
├── docs/               ← ORCHESTRATOR_DESIGN.md, EVALUATION_DESIGN.md, BUILD_VS_BUY_AUDIT.md (планы, не реализация)
├── agents/             ← core/: модели, интерфейсы, состояние, контекст (этап 3.5 закрыт); gateway/, llmops/ — впереди по плану
├── scripts/            ← ingest.py — загрузка документов в Qdrant
├── ingest_all.bat      ← прогон ingest под Windows (ASCII-only, PYTHONPATH)
```
Локальный путь: `C:\Users\User\Projects\local-agentic-platform`. Git identity в репо: AMTagirov / noreply.

## Прогресс

- ✅ **Фаза 0 закрыта**: Basalt работает, замеры сняты (2 прогона).
  - Скорость генерации ~190–350 токенов в секунду на ~1000 токенов — норма для MoE 35B-A3B на 16 ГБ видеопамяти.
  - **Задержка первого токена 2,5–4,9 с** на коротких запросах — подозрительно много, кандидат на диагностику в Фазе 5.
  - Кэш подсказок работает. Скорость на коротких ответах «прыгает» (124 vs 547 токенов в секунду) — вероятно, из-за ускоренного предположения следующих токенов; в замерах фиксировать зердо/промпты.
  - Результаты: `benchmarks/results/baseline_2026-12-11.md`.
- ✅ **Фаза 1 закрыта (MCP: filesystem + shell)** — чек-лист в ROADMAP.md отмечен:
  - `mcp/filesystem-server/server.py`: list_dir, read_file, search_files, write_file.
    Защита: белый список папок (C:\Users\User\Projects + C:\Users\User\Documents),
    `_resolve_safe` (resolve + is_relative_to), отказы через ToolError (текст уходит модели),
    в поиске — обход .venv/.git/__pycache__ и лимит 100 совпадений; бинарники и файлы >100 КБ отклоняются.
  - `mcp/shell-server/server.py`: run_command — закрытый список команд (пока только git),
    запуск списком аргументов (shell=True не используется), таймаут 30 с, обрезка вывода до 3000 знаков.
  - `mcp/registry.yaml` — список серверов (name, path, used_by: cherry-studio).
  - Окружение: Python 3.14.5, SDK mcp 2.3.0, venv в корне. В Cherry Studio оба сервера подключены
    через «Import from JSON» (транспорт stdio). Имена инструментов в чате начинаются с mcp__<id сервера>__.
  - **Финальный тест пройден живьём:** агент прочитал проект через MCP-инструменты (list_dir, read_file),
    объяснил структуру и поправил файл (write_file). Подтверждены отказы: путь вне белого списка,
    «это папка, а не файл». Встроенные инструменты Cherry Studio (View/Find/Write) модель любит
    подхватывать сама — в промпте нужно явно называть нужные MCP-инструменты, и тогда они работают.
  - Ключевые коммиты: dbd5911 (shell), 795306e (registry), 2f9fc97 (write_file), 852a919 (чек-лист ROADMAP).
- ✅ **Фаза 2 (память) закрыта.** Дизайн решён (не переобосновывать):
  - Память — обычный файл `memory/MEMORY.md` в корне проекта (видно в git, можно откатить). Формат — обычный текст: заголовок, секция с датой `## ГГГГ-ММ-ДД`, под ней факты строками `- текст`. Шаблон создан и закоммичен.
  - Инструменты — минимум: `read_memory` + `write_memory`. Поиск по памяти — только если файл вырастет. Суммаризация длинных чатов — отложена до конца этапа.
  - Ядро `mcp/memory-server/memory.py` — обычные функции **отдельно от MCP-сервера**: проверяются скриптом `test_memory.py` без Cherry Studio; сервер потом — тонкая обёртка.
  - Решения по `append_entry` (утверждены пользователем): файла нет → **создаём**, не ошибка (одинаково с `read_memory`); ищем **ровно сегодняшнюю** секцию `## <today>` (не «самую свежую», без переносов); пустой текст (одни пробелы) → **отказ**, не тихий пропуск.
  - Правило Фазы 1 закрепляется: предвиденный отказ = `ToolError` (текст уходит модели), всё прочее — настоящая ошибка.
  - ✅ **Этап 1 закрыт:** ядро `mcp/memory-server/memory.py` (`read_memory`, `append_entry`) + `test_memory.py` — 5 тестов зелёные (`python -m unittest test_memory -v`). Тесты живут в `TemporaryDirectory`, настоящий `MEMORY.md` не трогают.
  - ✅ **Этап 2 закрыт:** MCP-сервер `mcp/memory-server/server.py` — `MCPServer("memory")`, инструменты `append_memory(text)` и `read_memory()`. Живой запуск (`python server.py` — висит и молчит, читая stdin — это успех) и дымовой тест `smoke_server.py` (4/4: список инструментов, вызов read, запись во временный файл через monkeypatch, пустой текст → ToolError) пройдены. Ключевые решения этапа: `import memory` + вызовы через атрибут модуля (не `from memory import ...` — иначе monkeypatch не виден серверу); `path` не выносится в аргументы инструмента (безопасность: prompt injection); `ValueError` в ядре конвертируется в `ToolError` на границе сервера; докстринг инструмента = «когда звать» + «что вернёт в каком формате» (контракт с моделью). Коммиты: 61b9ce5, dd2c2f2, 4f37472.
  - ✅ **Этап 3 закрыт (2026-12-16):** memory-server подключён в Cherry Studio (Import from JSON: command = `.venv/Scripts/python.exe`, args = путь к `server.py`; Python сам кладёт каталог скрипта в `sys.path`, поэтому `import memory` находит соседа). Живой тест пройден: «помни, что я…» → `append_memory` записал секцию `## 2026-12-16` в `memory/MEMORY.md` → в НОВОЙ сессии агент сам вызвал `read_memory` и ответил фактом. Критерий готовности ROADMAP выполнен.
  - **Слабое место пользователя (вернуться в следующей контрольной):** докстринги как контракт с моделью — путает «когда звать» с «что делает», теряет формат возвращаемого текста.
  - ✅ **Суммаризация длинных чатов закрыта:** правило вписано в системный промпт агента (что писать/как сжато/что не писать), пробный прогон пройден. Отдельный скрипт не нужен — модель видит историю чата, код не видит.
  - Ключевой коммит: 797e94d (registry.yaml + чистка server.py).
- ✅ **Фаза 3 (Local RAG) закрыта.** План: 5 этапов — 1) разведка, 2) порядок данных, 3) Basalt вместо Ollama, 4) MCP-сервер `search_kb`, 5) живой тест «PDF → вопрос → ответ с цитатой».
  - ✅ **Этап 1 (разведка) закрыт.** Карта `local-rag-project` снята (клон-сосед `C:\Users\User\Projects\local-rag-project`). Берём: `document_parser`, `text_splitter`, `embedding_service` (multilingual-e5-large), `sparse_embedding_service` (BM25 через fastembed), `vector_store_service`, `reranker_service` (bge-reranker-v2-m3), `core/interfaces.py`, `config/schema.py` (целиком — фабрика `create_document_parser` требует полный `RAGConfig`). Выбрасываем: Chainlit UI, `llama_cpp_service.py` (мёртв, grep пуст), eval-слой (ragas/mlflow/pandas), `python-pptx`, `start.py`, `test_rag.py`, `core/utils.py` (никем не импортируется), `document_analysis_service.py` (OCR — ленивый импорт внутри свойства `analyzer`, при `document_analysis.enabled: false` не выполнится). Гибридный поиск = RRF средствами Qdrant (`Prefetch` ×2 + `FusionQuery(fusion=RRF)`), `rrf_k` обычно 60. `llm_service` сегодня НЕ переносим (станет Basalt-совместимым на этапе 3).
  - ✅ **Этап 2 (порядок данных) закрыт.** Qdrant поднят: `rag/docker-compose.yml`, образ запинен `qdrant/qdrant:v1.20.4`, том `./store:/qdrant/storage`, `restart: always`, контейнер `qdrant_rag`, HTTP `localhost:6333` отвечает. Перенос кода выполнен: `rag/services/` (6 сервисов), `rag/core/interfaces.py`, `rag/config/schema.py` + `__init__.py` везде; импорты переклеены `src.` → `rag.`; `py_compile` и дымовой тест импортов из корня (`ALL IMPORTS OK`) пройдены. `.gitignore`: `rag/store/*.db` заменено на `rag/store/` (рантайм-данные Qdrant целиком вне git; compose-файл — рецепт, он в git). Коммит da4fe26.
  - ✅ **Этап 3 (Basalt вместо Ollama) закрыт** (2bbdbab): `llm_service` перенесён в `rag/services/` и переписан под OpenAI-совместимый API Basalt; `rag/config.yaml` собран; `rag/requirements.txt` зафиксирован (3f2e633).
  - ✅ **Этап 4 (MCP-сервер `search_kb`) закрыт** (7ab3f10): `mcp/search-kb-server/server.py` — гибридный поиск (RRF средствами Qdrant) + реранкер; `MAX_TOP_K = 20`; раздельные try/except на поиск и реранкер; пустой результат — это `return` текста, не `ToolError`; в Cherry Studio сервер зелёный (`env.PYTHONPATH` = корень проекта, путь к `server.py` абсолютный).
  - ✅ **Этап 5 (живой тест «PDF → вопрос → ответ») закрыт** (4ef6057 + 3abf1e1): `scripts/ingest.py` — скрипт загрузки (парсер → чанки → dense+sparse эмбеддинги → upsert), payload-контракт `{text, file_name, chunk_index}`; `ingest_all.bat` в корне (ASCII-only, `set PYTHONPATH=`, абсолютный путь к python); юнит- и интеграционные тесты `mcp/search-kb-server/test_server.py` + `pytest.ini`. Живые тесты пройдены: попадание по насосу «Север-12» и честный промах по квантовым компьютерам.
  - **Следующий шаг — этап 3.5** (интерфейсы оркестратора) и технический долг (ROADMAP, раздел 2.3): порог релевантности, боевой документ вместо тестового PDF, диспетчер парсеров по расширению, мёртвый код `_get_already_indexed_files`.
- ✅ **Этап 3.5 (интерфейсы оркестратора) закрыт (2027-01-01).** Код писал пользователь руками;
  работа шла в Qwen Code после переноса из Cherry Studio (см. `CONTEXT.md`).
  - Файлы: `agents/core/interfaces.py` (138 строк, 7 ABC: ModelProvider, ToolRegistry, ToolExecutor,
    MemoryProvider, RetrievalProvider, ExecutionPolicy, EventLogger); `agents/core/models.py` (32 строки:
    ToolCall, TokenUsage, ModelResponse); `agents/core/state.py` (14 строк: AgentState, TypedDict, 8 полей);
    `agents/core/context.py` (15 строк: ExecutionContext — frozen dataclass, лимиты max_iterations=8,
    token_budget=12000, timeout_s=600).
  - Решения этапа: данные ≠ поведение (ABC → interfaces.py; TypedDict/dataclass → state.py, context.py);
    ExecutionPolicy — только `is_tool_allowed`, без should_retry (ключевое решение 13);
    `memory/MEMORY.md` снят с трекинга git как runtime-файл (67ea958).
  - Проверки: `get_type_hints()` по всем модулям — аннотации валидны; frozen-датакласс реально запрещает
    мутацию (живая проверка: `ctx.max_iterations = 99` → ошибка); langgraph 1.3.5 импортируется на
    Python 3.14.5 — риск №1 ROADMAP снят. DoD выполнен: интерфейсы импортируются, докстринги = контракт.
  - Контрольная работа сдана (два пункта — со второй попытки). **Слабые места — вернуться в следующей контрольной:**
    1) async-синтаксис: `await` — только перед корутиной (`generate`); асинхронный генератор
    (`generate_stream`) итерируется `async for`, не обычным `for`; 2) на Python 3.14 сломанные аннотации
    не дают исключений ни при импорте, ни при `py_compile` — ловятся только `get_type_hints()`/сравнением;
    3) механизм ABC: TypeError возникает при инстанциировании класса с нереализованными `@abstractmethod`,
    а не при вызове метода.
  - Коммиты: 2e49ed0 (код + чек-листы ROADMAP/ORCHESTRATOR_DESIGN), 67ea958 (.gitignore + git rm --cached
    memory/MEMORY.md). Оба запушены в origin/main.

## Важные активы и связи

- **`github.com/AMTagirov/local-rag-project`** — старый RAG-проект (гибридный dense+sparse поиск, bge-reranker-v2-m3, Qdrant, eval-скрипты, MLflow). Фаза 3 = **интегрировать его**, а не строить с нуля (см. ROADMAP). Chainlit UI и Ollama выбрасываем; LLM → Basalt.
- Пользователь: средний уровень разработки, ~20 ч/неделю, язык общения — русский.
- Белый список папок утверждён: `C:\Users\User\Projects` и `C:\Users\User\Documents`.

## Открытые вопросы

1. Задержка первого токена 2,5–4,9 с — откуда (обработка запроса? диск? n-gram таблица)? → диагностика в R1/v0.1 (проверка достоверности benchmark-аппаратуры), не чинить раньше времени.
2. NVFP4 vs MXFP8, флаг `--ple-i` (n-gram таблица из памяти), параллельность — замеры v0.4/v0.5 (P2).
3. ~~Shell-сервер~~ — закрыто в Фазе 1: run_command с закрытым списком команд, без shell=True, таймаут 30 с.
4. Отложенная задача из Фазы 3: в клоне `local-rag-project` висит staged-удаление `Zone.Identifier`-файлов; при следующем походе туда закоммитить удаление и добавить `*Zone.Identifier` в его `.gitignore`.
5. Судьба `smoke_server.py` (memory): оставить как регрессионный дымовой тест или удалить — не решено.
6. Необсуждённые пункты ревью `smoke_server.py`: `finally` для восстановления `original`; `except ToolError` вместо `except Exception`; проверка возвращённого `content` у `append_memory`; хрупкость monkeypatch'а; судьба `tempfile.mkdtemp()`.

## Как продолжить (для нового агента)

1. Прочитай этот файл, `ROADMAP.md`, `docs/ORCHESTRATOR_DESIGN.md`, `benchmarks/results/`.
2. Этап 3.5 закрыт (2027-01-01, см. «Прогресс»): 9 абстракций в `agents/core/` написаны, проверены и закоммичены; оркестратор как runtime — не реализуется до v0.1. Технический долг Фазы 3 (ROADMAP, раздел 2.3) по-прежнему открыт: порог релевантности, боевой документ вместо тестового PDF, диспетчер парсеров по расширению, мёртвый код `_get_already_indexed_files`.
3. Следующий шаг — **R0 Harness Research** (ROADMAP, раздел 6.1): R0.1 Build vs Buy аудит (шаблон готов: `docs/BUILD_VS_BUY_AUDIT.md`, раздел 2 пуст — заполняется пользователем) → R0.2 учебный Minimal Agent Loop в `experiments/minimal_loop/` (изолирован от основного runtime) → R0.3 теория. Затем **R1 Evaluation Baseline**, затем **v0.1 Standalone Agent Harness** (граф LangGraph llm → tools → end, адаптеры, CLI/API). Порядок релизов переработан 2026-12-21: старые Фазы 4/4Б/4В заменены на v0.1–v0.5.
4. Правила проверки: любые правки кода MCP-сервера требуют **перезапуска сервера в Cherry Studio**; результат теста засчитывается только при имени инструмента с `mcp__<id сервера>__`; свойства установленных пакетов не утверждать по памяти — проверять живым запуском (Python 3.14.5, mcp 2.3.0, pyyaml 6.0.4). Модули пакета `rag` импортировать по пути от корня (`from rag.services...`), не запускать файлы по месту — `sys.path[0]` при запуске скрипта равен папке скрипта, а не cwd.
5. Команды пользователя — только PowerShell-синтаксис, из корня проекта интерпретатор `.venv/Scripts/python.exe`, из `mcp/<server>` — `../../.venv/...`; сырые строки `r"..."` для путей Windows.
6. Формат ответов: структура + оценка трудозатрат, таблицы, практические советы. Инструкции — по шагам, код пишет пользователь.
7. Не выдумывать новых фич сверх ROADMAP; всё лишнее — в раздел «дорожная карта v2» в README.