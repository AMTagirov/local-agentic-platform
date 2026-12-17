# Local Agentic AI Platform

Локальная альтернатива ChatGPT на собственном железе:
**Qwen4-35B-A3B (Basalt, NVFP4) + Cherry Studio + MCP-инструменты + память + RAG + собственный агентный оркестратор.**

Железо: RTX 5080 Laptop 16GB · 32GB RAM · ASUS ROG SCAR 18 (2025)

## Архитектура

```
Cherry Studio / CLI ──► gateway (proxy) ──► оркестратор (LangGraph)
                                              │  AgentState · TaskRouter · Planner
                                              │  Executor · Verifier · EventLogger
                        ┌──────────┬──────────┼───────────┐
                        ▼          ▼          ▼           ▼
                     MCP tools   память     RAG (Qdrant)  Basalt API
                  (fs, shell,  (MEMORY.md)  (гибридный     (инференс,
                   memory,                         поиск)   16GB VRAM)
                   search_kb)
```

Центральный компонент — **агентный оркестратор** в `agents/`: управляет агентным циклом,
маршрутизирует запросы, декомпозирует задачи и собирает метрики. Дизайн и план итераций
v0.1–v0.4: [docs/ORCHESTRATOR_DESIGN.md](docs/ORCHESTRATOR_DESIGN.md).

## Дорожная карта

См. [ROADMAP.md](ROADMAP.md) — фазы с чек-листами, DoD и оценкой трудозатрат (~14 недель).

## Baseline

Первые замеры инференса: [benchmarks/results/baseline_2026-12-11.md](benchmarks/results/baseline_2026-12-11.md)

## Roadmap v2 (не в текущем скоупе)

- VS Code + Continue как IDE-клиент
- Resource-Aware оркестрация (Resource Manager, выбор моделей под VRAM/RAM)
- Whisper/TTS голосовой ввод-вывод
- ComfyUI для изображений
- Свой веб-дашборд
