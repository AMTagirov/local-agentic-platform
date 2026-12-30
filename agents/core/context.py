from dataclasses import dataclass


@dataclass(frozen=True)
class ExecutionContext:
    """Ограничения конкретного прогона агента.

    Числа, которые граф читает, чтобы принять решение
    (например: iteration >= max_iterations → конец с ошибкой).
    """

    max_iterations: int = 8    # лимит итераций цикла; 8 — дефолт из ROADMAP.
    token_budget: int = 12000    # суммарный бюджет входных токенов на прогон; при превышении - остановка.                   
    timeout_s: int = 600         # общий таймаут прогона в секундах; агент не должен работать бесконечно.
    