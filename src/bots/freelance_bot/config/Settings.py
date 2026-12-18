from dataclasses import dataclass


@dataclass(frozen=True)
class BotSettings:
    """Runtime-настройки бота (хранятся в MongoDB, редактируются через Telegram)."""

    poll_interval_minutes: int = 60
    work_start_hour: int = 7
    work_end_hour: int = 19
    keywords: tuple[str, ...] = ()
    categories: tuple[str, ...] = ()
    max_bid_count: int = 35
    is_remote_job: bool = False  # False = только проекты (API is_remote_job=false)
    skip_premium: bool = True
    skip_personal: bool = True
    scan_enabled: bool = True


DEFAULT_SETTINGS = BotSettings()

# Коллекция MongoDB для singleton-документа настроек.
SETTINGS_COLLECTION = "settings"

# Потолок страниц GET /v2/projects за цикл. Стоп раньше — по свежести (сегодня).
MAX_PAGES_TO_SCAN = 10

# Ежедневная очистка seen-проектов (cron, Europe/Kyiv). После рабочих часов.
PROJECTS_CLEANUP_HOUR = 22

# Title phrase filter in ProjectPicker. Off until we have a keyword list.
USE_TITLE_FILTER = False


@dataclass(frozen=True)
class TodayReportConfig:
    """Manual /today digest. Not stored in Mongo."""

    list_cap: int = 5
    profile_cap: int = 10
    profile_chunk: int = 5
    message_limit: int = 3500
    max_bid_count: int = 10  # keep bid_count < this
    min_budget_amount: int = 5000  # keep amount > this
    budget_currency: str = "UAH"


TODAY_REPORT = TodayReportConfig()


@dataclass
class SettingsDocument:
    """Имена полей документа в коллекции settings."""

    key: str = "key"
    poll_interval_minutes: str = "poll_interval_minutes"
    work_start_hour: str = "work_start_hour"
    work_end_hour: str = "work_end_hour"
    keywords: str = "keywords"
    categories: str = "categories"
    max_bid_count: str = "max_bid_count"
    is_remote_job: str = "is_remote_job"
    skip_premium: str = "skip_premium"
    skip_personal: str = "skip_personal"
    scan_enabled: str = "scan_enabled"


SETTINGS = SettingsDocument()
SETTINGS_DOC_KEY = "default"
