from dataclasses import dataclass, field


@dataclass
class ScoreMatch:
    """Одно совпадение ключевого слова и его вес."""

    keyword: str
    weight: int


@dataclass
class ScoreResult:
    """Результат скоринга проекта (stage 1+)."""

    total: int = 0
    matches: list[ScoreMatch] = field(default_factory=list)
