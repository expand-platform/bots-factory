from bots.freelance_bot.models.ProjectCard import ProjectCard
from bots.freelance_bot.models.Score import ScoreResult


class ProjectScorer:
    """
    Скоринг проектов FreelanceHunt (M1).

    Позже: веса из настроек бота (MongoDB), матчинг по title + excerpt,
    порог notify, breakdown для Notifier.
    """

    DEFAULT_THRESHOLD = 10

    def score(self, project: ProjectCard) -> ScoreResult:
        """Посчитать score для ProjectCard."""
        raise NotImplementedError

    def passes(self, result: ScoreResult, *, threshold: int | None = None) -> bool:
        """True, если score >= порога (дефолт DEFAULT_THRESHOLD)."""
        raise NotImplementedError

    def format_breakdown(self, result: ScoreResult) -> str:
        """Текст breakdown для Telegram-уведомления."""
        raise NotImplementedError
