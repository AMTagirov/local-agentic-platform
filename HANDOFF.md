# HANDOFF — состояние проекта local-agentic-platform

> Документ передачи контекста между агентами. Читать вместе с `ROADMAP.md` и `README.md`.
> Дата: 2026-12-12 (обновлён после закрытия Фазы 1). Репозиторий: https://github.com/AMTagirov/local-agentic-platform (public, ветка `main`).

## Что за проект

Личная **Local Agentic AI Platform** — не витрина, а ежедневный рабочий инструмент: локальная альтернатива ChatGPT.
Пользователь (GitHub: **AMTagirov**) строит её сам; ассистент даёт инструкции, направление и ревьюит код.
**Ключевое правило работы:** код пользователь пишет руками, агент — служебные скрипты и ревью.

## Железо и рантайм

- ASUS ROG Scar 18 2025: **RTX 5080 Laptop (16 GB VRAM, sm_120 Blackwell), 32 GB RAM**, Windows 11 нативно.
- LLM: **Qwen4-35B-A3B (NVFP4, ~34 GB файл)** через **Basalt** (локальный inference engine, `basalt serve`).
  - API уже работает: `http://localhost:8080/v1/models`, модель `Qwen4-35B-A3B`, `n_ctx=65536`, text+image.
  - OpenAI- и Anthropic-совместимый API из коробки; spec decoding встроен (MTP + DFlash 2 drafter).
  - Модель: `jesdga/Qwen4-35B-A3B-Basalt` на HuggingFace. NVFP4 требует Basalt ≥ 0.7.0.
- UI: **Cherry Studio** (свой UI не строим — это решение принято).
- Контекст n_ctx 65536 при 16 GB VRAM — KV-cache и длина контекста темы Фазы 5.

## Ключевые решения (не переобосновывать без новых данных)

1. **Windows нативно, без WSL** — Basalt работает под CUDA нативно, NTFS-доступ, нет Linux-only зависимостей в фазах 0–4. Docker Desktop — для инфраструктуры (Qdrant, позже Langfuse/Postgres).
2. **Cherry Studio = интерфейс** — экономия 3–4 недель.
3. **Не писать агентный фреймворк с нуля** — LangGraph или Pydantic-AI ( Фаза 4).
4. **Свои Resource Manager / Task Scheduler / Task Router не нужны** — Basalt сам управляет VRAM/RAM. Всё это → roadmap v2.
5. MCP-серверы: **Python + официальный SDK `mcp`** (FastMCP), транспорт stdio.
6. **Бенчмарк `benchmarks/baseline_bench.py` — эталон**: те же промпты/параметры во всех замерах, менять только сравниваемый параметр, ≥2 прогона, в отчёт — среднее.
7. Каждая фаза = законченный продукт; можно остановиться в любой точке.

## Структура репо

```
local-agentic-platform/
├── ROADMAP.md          ← фазы 0–5, сроки, критерии готовности (читать обязательно)
├── HANDOFF.md          ← этот файл
├── benchmarks/         ← baseline_bench.py + результаты
├── mcp/                ← filesystem-server, shell-server, memory-server
├── rag/                ← Фаза 3: интеграция AMTagirov/local-rag-project
├── agents/, gateway/, llmops/, scripts/
```
Локальный путь: `C:\Users\User\Projects\local-agentic-platform`. Git identity в репо: AMTagirov / noreply.

## Прогресс

- ✅ **Фаза 0 закрыта**: Basalt работает, baseline снят (2 прогона).
  - Скорость генерации ~190–350 ток/с на ~1000 токенов — норма для MoE 35B-A3B на 16 GB.
  - **TTFT 2.5–4.9 с** на коротких промптах — подозрительно много, кандидат на диагностику в Фазе 5.
  - Prompt caching работает. Скорость на коротких ответах «прыгает» (124 vs 547 ток/с) — вероятно acceptance rate spec decoding; в evals фиксировать seed/промпты.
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
- ⏭ Дальше: **Фаза 2 (память)** — mcp/memory-server (папка пустая, только .gitkeep), memory.py, суммаризация чатов.

## Важные активы и связи

- **`github.com/AMTagirov/local-rag-project`** — старый RAG-проект (гибридный dense+sparse поиск, bge-reranker-v2-m3, Qdrant, eval-скрипты, MLflow). Фаза 3 = **интегрировать его**, а не строить с нуля (см. ROADMAP). Chainlit UI и Ollama выбрасываем; LLM → Basalt.
- Пользователь: средний уровень разработки, ~20 ч/неделю, язык общения — русский.
- Белый список папок утверждён: `C:\Users\User\Projects` и `C:\Users\User\Documents`.

## Открытые вопросы

1. TTFT 2.5–4.9 с — откуда (preprocessing? диск? n-gram таблица)? → диагностика в Фазе 5, не чинить раньше времени.
2. NVFP4 vs MXFP8, флаг `--ple-i` (n-gram таблица из RAM), параллельность — замеры Фазы 5.
3. ~~Shell-сервер~~ — закрыто в Фазе 1: run_command с закрытым списком команд, без shell=True, таймаут 30 с.

## Как продолжить (для нового агента)

1. Прочитай этот файл, `ROADMAP.md`, `benchmarks/results/`.
2. Текущий шаг: **Фаза 2 — memory-сервер**: сначала дизайн (что храним, когда агент пишет память), потом код по той же схеме, что filesystem- и shell-серверы.
3. Формат ответов: структура + оценка трудозатрат, таблицы, практические советы. Инструкции — по шагам, код пишет пользователь.
4. Не выдумывать новых фич сверх ROADMAP; всё лишнее — в раздел «roadmap v2» в README.