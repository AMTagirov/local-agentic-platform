# Local Agentic Platform

**Resource-Aware Adaptive Agent Harness for Local LLMs** — собственный агентный харнес для локальных
моделей: агентный цикл, состояние, контекст, инструменты, память, RAG и политики выполнения под
управлением платформы. Одновременно — ежедневный рабочий инструмент (локальная альтернатива ChatGPT)
и исследовательский стенд для экспериментальной оптимизации локальных LLM.

Железо: RTX 5080 Laptop 16GB · 32GB RAM · ASUS ROG SCAR 18 (2025) · Windows 11 native
Модель: Qwen4-35B-A3B через **Basalt** (NVFP4, OpenAI-совместимый API)

## Архитектура

```
Клиенты (взаимозаменяемые): Cherry Studio · CLI · FastAPI (OpenAI-compatible)
        │
        ▼
┌──────────────────────────────────────────────────────────────┐
│ HARNESS (agents/) — собственный код                           │
│  граф (LangGraph): llm → tools → end                          │
│  ModelProvider · ToolRegistry · ToolExecutor · MemoryProvider │
│  RetrievalProvider · AgentState · ExecutionContext ·          │
│  ExecutionPolicy · EventLogger                                │
└──────────────────────────────────────────────────────────────┘
        │                  │                  │
        ▼                  ▼                  ▼
  Basalt (инференс)   MCP-серверы        Qdrant (RAG)
  localhost:8080/v1   fs/shell/memory/   localhost:6333
                      search-kb
EventLogger (JSONL) ──► llmops/ (Langfuse как потребитель событий)
```

Cherry Studio — **заменяемый клиент**, а не среда выполнения агента: критерий готовности harness —
работа через CLI/API при выключенной Cherry Studio. Агентный цикл не дублируется между клиентом и
платформой. Basalt — основной inference backend; доступ к модели — через `ModelProvider`, что
позволяет подключить другой совместимый backend без изменения ядра.

## Статус

Реализовано и подтверждено: MCP-серверы (filesystem, shell, memory, search-kb), RAG-пайплайн
(гибридный dense+sparse поиск + реранкер, Qdrant), ingest документов, baseline-замеры инференса.
Впереди: этапы Harness Research и Evaluation Baseline, затем релизы v0.1–v0.5.
Подробности и чек-листы — [ROADMAP.md](ROADMAP.md).

## Дорожная карта

- **Этап 3.5** — интерфейсы оркестратора (идёт).
- **R0 Harness Research** — ограниченный Build vs Buy аудит (Deep Agents, LangGraph и др.) + учебный
  Minimal Agent Loop.
- **R1 Evaluation Baseline** — 15–20 тестовых задач + раннер метрик.
- **v0.1** — Standalone Agent Harness (CLI + минимальный API + тесты + эксперименты).
- **v0.2** — Model-Aware Adaptive Harness (роутер, адаптивный контекст, верификатор).
- **v0.3** — ML-Based Harness Optimization.
- **v0.4 / v0.5** — Resource-Aware и Energy-Aware оркестрация (исследовательские, P2).
- **Ветка Multi-Agent** — экспериментальная, не обязательный этап.

Дизайн компонентов и каталог экспериментов E1–E9: [docs/ORCHESTRATOR_DESIGN.md](docs/ORCHESTRATOR_DESIGN.md).
Дизайн оценки: [docs/EVALUATION_DESIGN.md](docs/EVALUATION_DESIGN.md).
Аудит готовых решений: [docs/BUILD_VS_BUY_AUDIT.md](docs/BUILD_VS_BUY_AUDIT.md).

## Baseline

Первые замеры инференса: [benchmarks/results/baseline_2026-12-11.md](benchmarks/results/baseline_2026-12-11.md)

## Принципы

1. Ежедневная полезность: всё, чем не пользуешься, вырезается или уходит в P2.
2. Не изобретаем готовое; своё пишем там, где есть образовательная или исследовательская ценность.
3. Каждый этап = законченный продукт.
4. Замеры важнее впечатлений: любое «стало лучше» подтверждается числами в `benchmarks/`.
5. Логирование и метрики — с первой версии (EventLogger с v0.1).