# BUILD_VS_BUY_AUDIT — аудит готовых решений

> Статус: **черновик фактов R0.1** — собран агентом (Qwen Code) 01.01.2027 по официальным
> источникам (GitHub/PyPI/доки, веб-проверки того же дня). Пользователь читает детализацию
> (раздел после матрицы), перепроверяет ключевые цитаты по ссылкам и сам заполняет выводы
> (2.4) после R0.2/R0.3.
> Создан: 2026-12-21 в рамках переработки Roadmap.
> Правило проекта: не дублировать зрелые open-source библиотеки без образовательной или
> исследовательской необходимости. Для каждого компонента — решение BUILD / ADOPT / EXTEND /
> BASELINE / DEFER.

## 1. Решения на уровне компонентов (приняты в ROADMAP, раздел 3.1)

Эти решения уже зафиксированы и здесь не пересматриваются без новых технических аргументов:

| Компонент | Решение | Обоснование |
|---|---|---|
| Агентный цикл (граф) | ADOPT LangGraph | решение 2026-12-17; checkpointing, условные рёбра, подграфы |
| Minimal Agent Loop | BUILD | учебная реализация + baseline; изолирована от runtime |
| MCP-клиент | ADOPT официальный SDK `mcp` | stdio-клиент; свой клиент = дублирование |
| MCP-серверы | готово (EXTEND) | работают: filesystem, shell, memory, search-kb |
| Память | готово (EXTEND) | MEMORY.md + memory-server |
| RAG | готово (EXTEND) | гибридный поиск + реранкер |
| CLI | ADOPT argparse/typer | рутинная задача |
| API | ADOPT FastAPI | OpenAI-compatible endpoint |
| Evaluation-аппаратура | BUILD | исследовательская ценность |
| Langfuse | ADOPT (P1) | потребитель событий EventLogger |
| ML-роутер | ADOPT CatBoost/LightGBM | интерпретируемость |
| Resource Scheduler | BUILD (P2) | исследовательский компонент |
| Inference engine | DEFER (никогда) | работа Basalt |
| Собственный UI | DEFER | Cherry Studio / CLI |
| Multi-Agent | DEFER → экспериментальная ветка | см. ROADMAP 6.8 |

## 2. Аудит фреймворков (заполняется в этапе R0)

### 2.1 Область аудита

Изучить актуальные версии (зафиксировать номер версии, дату, ссылку на документацию/репозиторий):

- **Deep Agents** (главное внимание);
- **LangGraph** (главное внимание);
- LangChain;
- Pi;
- Pydantic AI;
- OpenCode;
- Qwen Code.

Источники: официальная документация и исходный код. Ограничить глубину аудита требованиями проекта —
это ограниченный по времени этап (≤ 25 ч на весь R0), а не многонедельное исследование всех фреймворков.

**Ограничение:** решение использовать LangGraph не пересматривается без новых технических аргументов.
Аудит отвечает на вопрос «что берём из готового и чему учимся», а не «меняем ли фреймворк».

**Версии и источники (зафиксировано 01.01.2027):**

| Фреймворк | Версия | Источник версии | Репозиторий / доки | Лицензия | Стек |
|---|---|---|---|---|---|
| Deep Agents | 0.7.58 (релиз 2026-12-27) | PyPI | github.com/langchain-ai/deepagents | MIT | Python ≥3.11, <4.0 |
| LangGraph | 1.3.6 (релиз 2026-12-22) | PyPI | docs.langchain.com/oss/python/langgraph/overview | MIT | Python ≥3.11* |
| LangChain | 1.7.1 (релиз 2026-12-21) | PyPI | docs.langchain.com (раздел agents) | н/д | Python ≥3.11 |
| Pi | тег v1.0.0; npm-версия не проверена | GitHub | github.com/earendil-works/pi (бывш. badlogic/pi-mono); pi.dev | MIT | TypeScript, Node ≥22.19 |
| Pydantic AI | 2.85.0 (релиз 2026-12-28) | PyPI | PyPI / ai.pydantic.dev | MIT | Python ≥3.11 |
| OpenCode | номер не зафиксирован (линейка ≥0.1.x) | GitHub | github.com/anomalyco/opencode (редирект с sst/opencode); opencode.ai | MIT | TypeScript, Bun |
| Qwen Code | рантайм сессии 0.31.1; в репо ветка v1.0.0-preview | сессия + GitHub | github.com/QwenLM/qwen-code | Apache-2.0 | TypeScript, Node ≥22 |

\* LangGraph: классификаторы PyPI перечисляют 3.11–3.13, но живая проверка в нашем `.venv`
подтвердила импорт на Python 3.14.5 (langgraph 1.3.5, 2026-12-25) — живая проверка важнее
классификаторов. Страницы npm (Qwen Code, Pi) на момент проверки недоступны (HTTP 403) —
точные версии пакетов не зафиксированы.

### 2.2 Критерии сравнения (12)

1. Архитектура агентного цикла.
2. Управление состоянием.
3. Middleware и точки расширения.
4. Управление контекстом.
5. Вызов инструментов.
6. MCP.
7. Память.
8. Субагенты.
9. Checkpointing.
10. Политики выполнения.
11. Возможность интеграции с локальными LLM (OpenAI-совместимый endpoint).
12. Возможность реализации собственных адаптивных политик без форка библиотеки.

### 2.3 Матрица (черновик от 01.01.2027)

| Критерий | Deep Agents | LangGraph | LangChain | Pi | Pydantic AI | OpenCode | Qwen Code |
|---|---|---|---|---|---|---|---|
| 1. Цикл | встроенный harness поверх create_agent | собирается вручную из узлов/рёбер; готового цикла нет | встроенная агентная архитектура (поверх LangGraph) | встроенный цикл (pi-agent-core) | типизированный цикл + готовый Harness | встроенный coding-агент (TUI), режимы build/plan | встроенный tool-loop с режимами подтверждений |
| 2. Состояние | состояние LangGraph; сменные state/store-бэкенды | типизированный state графа; узлы возвращают обновления | состояние LangGraph под капотом | state-management в agent-core; durable-рантайм | типизированные зависимости RunContext | сессии (детали в доках) | сессии (/resume); заметки Auto-Memory |
| 3. Middleware | bundled middleware; «override or replace any piece» | на обзорной странице не упомянут — см. доки | create_agent — harness «без bundled middleware» (по README Deep Agents) | extensions / skills / packages | не проверено | plugins | hooks: события жизненного цикла |
| 4. Контекст | суммаризация тредов; вынос tool-выводов на диск | память: состояние треда + между сессиями | не проверено (docs/agents) | prompt-шаблоны; контекст рабочей директории | output_type/guardrails; детали не проверены | не проверено (docs/config) | компакция в README не упомянута; токен-бюджет /goal |
| 5. Tool calls | свои функции или MCP-серверы; HITL-одобрение | тулы как блокинг-билдинг; LangChain не обязателен | готовые интеграции | tool calling + встроенные инструменты (shell) | @agent.tool: схема из сигнатуры+docstring, валидация | встроенные тулы + plugins; bash с разрешениями | тулы + MCP + LSP (exp); skills |
| 6. MCP | да: «any MCP server» | на обзорной странице не упомянут | не проверено | на странице не заявлен явно | встроенно: MCP('https://...') | да: «connecting MCP servers» (docs/mcp-servers) | да, полноценно: tools/resources/prompts |
| 7. Память | persistent memory (сменные бэкенды, между сессиями) | память треда + долговременная между сессиями | не проверено | durable: разговоры/задачи/документы | память в Pydantic AI Harness | не проверено | Auto-Memory; QWEN.md/AGENTS.md авто-загрузка |
| 8. Субагенты | да, изолированные контекстные окна | сабграфы; любой CompiledStateGraph — как узел | не проверено | сознательно нет; возможно через пакеты | субагенты в Harness | general (@general) | SubAgents (fg/bg); Agent Teams (exp) |
| 9. Checkpointing | через LangGraph (persistence, checkpointing) | «Checkpoint state and resume»; бэкенды — в доках | durable execution через LangGraph | durable-рантайм (детали не проверены) | 10 durable-движков (Temporal, DBOS…) | не проверено | не проверено; sandbox + git worktrees |
| 10. Политики | HITL: approve/edit/reject; планирование | interrupts (HITL), durable execution, streaming | не проверено | системы разрешений нет — права пользователя; изоляция контейнерами | guardrails; HITL-одобрение; deferred-инструменты | режимы build/plan; разрешения | режимы подтверждений; токен-бюджет; верификатор /goal |
| 11. Локальные LLM | любая tool-calling модель; Ollama/vLLM/llama.cpp | модель не привязана; любой chat model | OpenAI/Anthropic/Google + интеграции | унифицированный API (OpenAI/Anthropic/Google и др.); локальные — не заявлены явно | Ollama в списке; смена модели — одна строка | много провайдеров + кастомные (docs/providers); локальные — не проверено | кастомные OpenAI-совместимые endpoint (базовый URL); Ollama/vLLM |
| 12. Свои политики без форка | «Extend, override, or replace any piece» | low-level API: политики — внутри своего графа | high-level; за глубокого контроля → LangGraph | философия «make your own»; Pi packages (npm/git) | публичный API + Gateway | plugins/config/commands | skills/hooks/workflows + SDK (TS/Python/Java) |

Ссылки на источники и цитаты — в детализации 2.3.1 под матрицей. «Не проверено» = не нашлось
на просмотренных 01.01.2027 страницах, а не отсутствие возможности.

#### 2.3.1 Детализация по фреймворкам (факты + ссылки, проверка 01.01.2027)

**Deep Agents 0.7.58** — github.com/langchain-ai/deepagents · PyPI: pypi.org/project/deepagents
- Позиционирование: «The batteries-included agent harness»; «an opinionated agent that runs out
  of the box. Extend, override, or replace any piece». Вдохновлён Claude Code.
- Слоёный пирог (цитата README): «LangGraph is the graph runtime. LangChain's `create_agent` is
  a minimal agent harness on top of it. Deep Agents is a more opinionated harness on top of
  `create_agent` — same building blocks, but with filesystem, sub-agents, context management,
  and skills bundled in».
- Фичи (README): субагенты с изолированными окнами контекста; файловая система (локальные/
  песочница/удалённые бэкенды); управление контекстом — «summarize long threads and offload tool
  outputs to disk»; shell; persistent memory (сменные state/store-бэкенды); HITL — «approve,
  edit, or reject tool calls before they run»; skills; инструменты — свои функции или MCP-серверы.
- Модели: «Model-agnostic — works with any LLM that supports tool calling»; self-hosted через
  Ollama, vLLM, llama.cpp; «Use any LangChain chat model».
- Расширяемость: любой LangGraph `CompiledStateGraph` можно передать субагентом в Deep Agent.
- Продакшен: tracing/eval/deploy через LangSmith; «built on LangGraph (streaming, persistence,
  checkpointing)». Есть JS-версия (deepagentsjs) и терминальный агент Deep Agents Code.
- Ценность для нас: ближайший аналог конечного харнеса проекта; источник идей для R0.3
  (управление контекстом, HITL, субагенты). Не проверено в деталях: лимиты итераций/токенов,
  API middleware.

**LangGraph 1.3.6** — docs.langchain.com/oss/python/langgraph/overview (старый адрес
langchain-ai.github.io/langgraph — редирект)
- «Low-level orchestration framework» для долгоживущих stateful-агентов; вдохновлён Pregel,
  Apache Beam, NetworkX; используется Klarna, Replit, Elastic.
- Рабочий поток: «You define workflows as graphs of shared state, nodes, and edges, and can mix
  deterministic steps with LLM-driven steps in the same graph». Состояние типизировано
  (пример доков: `StateGraph(MessagesState)`).
- Готового агентного цикла НЕТ: «It does not prescribe prompts or agent architecture»;
  «If you want a higher-level agent loop first, use Deep Agents or LangChain agents. Use
  LangGraph when you need explicit control over state and control flow».
- Persistence: «Checkpoint state and resume after failures or pauses»; Memory: «Short-term
  thread state and longer-term memory across sessions». HITL: «Pause execution, inspect or
  edit state, then continue». Streaming: токены, обновления состояния, события.
- «LangGraph does not require LangChain» — модели и тулы подключаются независимо.
- Ценность для нас: рантайм v0.1 (ADOPT). Граф llm → tools → end собираем руками — это и есть
  учебная цель. Не проверено: условные рёбра (страница graph-api), бэкенды чекпоинтеров
  (страница persistence), middleware.

**LangChain 1.7.1** — docs.langchain.com
- «The easiest way to start building agents»: «pre-built agent architecture and model
  integrations»; агентные фреймворки построены поверх LangGraph (durable execution, streaming,
  HITL, persistence).
- `create_agent` — минимальный harness экосистемы (формулировка — из README Deep Agents:
  «a minimal agent harness … without the bundled middleware»).
- Ценность для нас: ориентир экосистемы, не цель интеграции. Детали (агентный API, MCP,
  память) в рамках quick-scan не проверялись.

**Pi (earendil-works/pi)** — github.com/earendil-works/pi (редирект с badlogic/pi-mono),
pi.dev · автор Mario Zechner (badlogic)
- «AI agent toolkit: unified LLM API, agent loop, TUI, coding agent CLI»;
  «Pi is a minimal, extensible agent harness that you can make your own».
- Сознательный минимализм: базовый фреймворк «skips features like sub-agents and plan mode»;
  встроенной системы разрешений нет — работает с правами запустившего пользователя,
  изоляция через контейнеры (Docker, микро-VM, OpenShell).
- Пакеты монорепо: pi-ai («Unified multi-provider LLM API»: OpenAI, Anthropic, Google и др.),
  pi-agent-core («Agent runtime with tool calling and state management»), pi-durable
  («Durable conversation, task, and document runtime»), pi-tui, coding-agent.
- Расширения: extensions, skills, prompt-шаблоны, Pi packages (npm/git). MCP на странице
  репозитория явно не заявлен.
- Ценность для нас: ближайшая по философии к нашему Minimal Loop (R0.2) — образец
  «минимального harness без магии»; стек TypeScript, напрямую не перенимаем.

**Pydantic AI 2.85.0** — PyPI: pypi.org/project/pydantic-ai · сайт ai.pydantic.dev
- «AI Agent Framework, the Pydantic way»: сквозная типобезопасность — типизированные
  инструменты, выходы (output_type), зависимости (RunContext).
- Тулы: `@agent.tool` / `@agent.tool_plain` — «сигнатура функции и её docstring автоматически
  становятся схемой инструмента»; валидация аргументов до вызова; deferred-инструменты и
  HITL-одобрение.
- MCP встроен как capability: `MCP('https://...')`; extras: mcp-skills, mcp-tasks.
- Модели: переключение — одна строка; в списке явно Ollama; Pydantic AI Gateway (один ключ,
  failover, мониторинг затрат).
- Durable execution: 10 движков (Temporal, DBOS, Prefect, Restate, AWS Lambda и др.).
- Pydantic AI Harness — готовый coding-агент: память, guardrails, субагенты, планирование.
- Ценность для нас: альтернатива, отклонённая решением 2026-12-17 в пользу LangGraph
  (обоснование — ORCHESTRATOR_DESIGN, раздел 2). Полезные паттерны для R0.3: типизированные
  тулы, guardrails, «схема из docstring».

**OpenCode (anomalyco/opencode)** — github.com/anomalyco/opencode (редирект с sst/opencode),
opencode.ai · ★238.5k
- Open-source AI-агент для кода: терминальная TUI + десктоп-приложение в бете (Rune);
  альтернатива Claude Code/Cursor в терминале. Стек: TypeScript, Bun, Turborepo, лицензия MIT.
- Режимы: build (полный доступ) / plan (read-only; разрешение перед bash-командами),
  переключение Tab. Встроенный субагент general — вызов `@general`.
- MCP: подтверждено — «connecting MCP servers» (docs: opencode.ai/docs/mcp-servers).
  Провайдеры: «built-in support for many LLM providers» + настройка кастомных
  (docs: opencode.ai/docs/providers); поддержка локальных моделей детально не проверена.
- Ценность для нас: эталон продуктового UX (режимы, разрешения, субагент), не библиотека
  для интеграции. Номер версии на странице репозитория не зафиксирован (упомянута линейка ≥0.1.x).

**Qwen Code (QwenLM/qwen-code)** — github.com/QwenLM/qwen-code · Apache-2.0
- Терминальный/десктопный/браузерный coding-агент команды Qwen (Alibaba). Исторически форк
  Gemini CLI v0.8.2; с версии v0.1 развитие независимое. Стек: TypeScript, Node ≥22, pnpm.
- Цикл: автономное выполнение инструментов с режимами подтверждений (per-call, auto-edit,
  Auto Mode, YOLO) — режимы, в которых работает и наша текущая сессия.
- Мультиагентность: SubAgents (foreground/background, свой контекст и набор инструментов);
  Agent Teams и Agent Arena — экспериментально; Dynamic Workflows (opt-in) — модель генерирует
  JS-workflow'ы оркестрации.
- Auto-Memory: агент ведёт заметки между сессиями; QWEN.md/AGENTS.md подгружаются автоматически.
  Skills: встроенные (/review, /batch) и создаваемые (/learn; Auto-Skills opt-in).
  Hooks: скрипты на события жизненного цикла (до/после вызова инструментов).
- MCP: полноценная поддержка (инструменты, ресурсы, промпты) + Computer/Browser Use
  (нативные MCP-инструменты) + LSP (экспериментально).
- Модели: мультипротокольность — OpenAI API с кастомным базовым URL, Anthropic, Gemini,
  Qwen API, локальные через Ollama/vLLM; переключение провайдера на лету.
- /goal — работа до принятия результата независимым верификатором в рамках токен-бюджета —
  живой прототип механики Verifier из v0.3.
- Ценность для нас: «живой» эталон харнеса в ежедневном рабочем процессе; источник идей для
  R0.3 (автономность, бюджет, верификация). Точная npm-версия не зафиксирована (npm недоступен,
  HTTP 403); в репо есть ветка v1.0.0-preview.

### 2.4 Выводы (заполняются по итогам R0)

- Что берём как BASELINE для сравнения (Deep Agents + Basalt — baseline №4 в оценке).
- Какие механики изучаем в документации Deep Agents/LangGraph и переносим ли в свой код (R0.3).
- Ограничения и риски каждой интеграции.
- Подтверждение/опровержение необходимости форка (ожидаемо: не нужен).

## 3. Minimal Agent Loop (этап R0.2)

Назначение: изучение фундаментальных механизмов harness + экспериментальный baseline.
Не превращать в параллельный полноценный фреймворк.

- Место: `experiments/minimal_loop/` (решение пользователя 2026-12-21).
- Изоляция: не импортируется основным runtime; основной runtime не импортирует его.
- Компоненты: ModelProvider; AgentState; построение контекста; обработка tool calls; Tool Executor;
  возврат результатов инструментов модели; условие завершения; ограничение числа итераций;
  обработка ошибок.
- Объём: ≤ ~300 строк.
- Без LangGraph и Deep Agents.