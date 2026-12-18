from dataclasses import dataclass


@dataclass
class BotButtons:
    main_menu: str = "main_menu"
    settings: str = "settings"
    work_hours: str = "work_hours"
    auto_scan: str = "auto_scan"
    poll_interval: str = "poll_interval"
    keywords: str = "keywords"
    categories: str = "categories"
    project_filters: str = "project_filters"
    jobs: str = "jobs"
    back: str = "back"


BOT_BUTTONS = BotButtons()

# Locale button_texts[auto_scan]: [enabled, disabled]
AUTO_SCAN_ENABLED_LABEL = 0
AUTO_SCAN_DISABLED_LABEL = 1

MENU_BUTTON_KEYS = (
    BOT_BUTTONS.main_menu,
    BOT_BUTTONS.settings,
    BOT_BUTTONS.work_hours,
    BOT_BUTTONS.auto_scan,
    BOT_BUTTONS.poll_interval,
    BOT_BUTTONS.keywords,
    BOT_BUTTONS.categories,
    BOT_BUTTONS.project_filters,
    BOT_BUTTONS.jobs,
    BOT_BUTTONS.back,
)

# Inline callbacks
TITLE_ADD_CALLBACK = "title-add"
TITLE_DELETE_CALLBACK = "title-del"
CATEGORY_ADD_CALLBACK = "cat-add"
CATEGORY_DELETE_CALLBACK = "cat-del"
FILTER_BIDS_CALLBACK = "flt-bids"
FILTER_REMOTE_CALLBACK = "flt-remote"
FILTER_PREMIUM_CALLBACK = "flt-premium"
FILTER_PERSONAL_CALLBACK = "flt-personal"
JOB_ENABLE_CALLBACK = "job-enable"
JOB_CANCEL_PREFIX = "job-cancel"
JOB_INFO_PREFIX = "job-info"


def collect_menu_button_labels(languages) -> set[str]:
    labels: set[str] = set()
    for button_key in MENU_BUTTON_KEYS:
        labels.update(languages.get_all_button_labels(button_key))
    return labels
