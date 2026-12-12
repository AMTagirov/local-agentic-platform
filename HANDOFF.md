# HANDOFF — состояние проекта local-agentic-platform

> Документ передачи контекста между агентами. Читать вместе с `ROADMAP.md` и `README.md`.
> Дата: 2026-12-11. Репозиторий: https://github.com/AMTagirov/local-agentic-platform (public, ветка `main`).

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
- 🔄 **Фаза 1 (MCP: filesystem + shell) — текущая**:
  - Выдана пошаговая инструкция по filesystem-серверу (FastMCP: `list_dir`, `read_file`, `search_files`; безопасность: whitelist ALLOWED-папок + `Path.resolve()` + проверка startswith; лимит ~100 KB; бинарники отсекать).
  - Пользователь поднимает venv в корне репо (`.venv`), пишет `mcp/filesystem-server/server.py` сам.
  - Cherry Studio конфиг (Windows): `command` = `C:\Users\User\Projects\local-agentic-platform\.venv\Scripts\python.exe`, `args` = `[абсолютный путь к server.py]`.
  - Тест-чеклист: list_dir в разрешённой папке; read_file отдаёт текст; путь вне whitelist → отказ; `../../` → отказ; большой файл → отказ без зависания чата.
- ⏭ Дальше: shell-сервер (на Windows — PowerShell/cmd, не bash; ограничения и подтверждения команд), затем Фаза 2 (память).

## Важные активы и связи

- **`github.com/AMTagirov/local-rag-project`** — старый RAG-проект (гибридный dense+sparse поиск, bge-reranker-v2-m3, Qdrant, eval-скрипты, MLflow). Фаза 3 = **интегрировать его**, а не строить с нуля (см. ROADMAP). Chainlit UI и Ollama выбрасываем; LLM → Basalt.
- Пользователь: средний уровень разработки, ~20 ч/неделю, язык общения — русский.
- Whitelist-кандидаты для filesystem-сервера: рабочие папки пользователя (`C:\Users\User\Documents` и т.п. — уточнить у пользователя, не угадывать).

## Открытые вопросы

1. TTFT 2.5–4.9 с — откуда (preprocessing? диск? n-gram таблица)? → диагностика в Фазе 5, не чинить раньше времени.
2. NVFP4 vs MXFP8, флаг `--ple-i` (n-gram таблица из RAM), параллельность — замеры Фазы 5.
3. Shell-сервер на Windows: какой шелл по умолчанию и какие команды подтверждать.

## Как продолжить (для нового агента)

1. Прочитай этот файл, `ROADMAP.md`, `benchmarks/results/`.
2. Текущий шаг: **ревью/разбор filesystem MCP-сервера** пользователя или помощь с ошибкой.
3. Формат ответов: структура + оценка трудозатрат, таблицы, практические советы. Инструкции — по шагам, код пишет пользователь.
4. Не выдумывать новых фич сверх ROADMAP; всё лишнее — в раздел «roadmap v2» в README.