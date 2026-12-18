from dataclasses import dataclass


@dataclass
class PollMessages:
    no_new_projects: str = "poll.no_new_projects"
    project: str = "poll.project"
    budget_missing: str = "poll.budget_missing"
    published_today: str = "poll.published_today"
    published_yesterday: str = "poll.published_yesterday"
    published_older: str = "poll.published_older"
    bids: str = "poll.bids"
    error: str = "poll.error"
    blocked: str = "poll.blocked"
    settings_menu: str = "poll.settings_menu"
    main_menu: str = "poll.main_menu"


POLL_MESSAGES = PollMessages()


@dataclass
class TodayMessages:
    summary: str = "today.summary"
    low_bids: str = "today.low_bids"
    low_bids_empty: str = "today.low_bids_empty"
    high_budget: str = "today.high_budget"
    high_budget_empty: str = "today.high_budget_empty"
    item: str = "today.item"
    item_with_budget: str = "today.item_with_budget"
    profile: str = "today.profile"
    profile_more: str = "today.profile_more"
    profile_empty: str = "today.profile_empty"
    profile_item: str = "today.profile_item"


TODAY_MESSAGES = TodayMessages()


@dataclass
class SettingsMessages:
    work_hours_prompt: str = "settings.work_hours_prompt"
    poll_interval_prompt: str = "settings.poll_interval_prompt"
    overview: str = "settings.overview"
    overview_none: str = "settings.overview_none"
    saved: str = "settings.saved"
    invalid_interval: str = "settings.invalid_interval"
    invalid_work_hours: str = "settings.invalid_work_hours"
    keywords_title: str = "settings.keywords_title"
    keywords_empty: str = "settings.keywords_empty"
    keyword_add_prompt: str = "settings.keyword_add_prompt"
    keyword_delete_prompt: str = "settings.keyword_delete_prompt"
    keyword_invalid: str = "settings.keyword_invalid"
    keyword_duplicate: str = "settings.keyword_duplicate"
    keyword_delete_invalid: str = "settings.keyword_delete_invalid"
    keyword_delete_empty: str = "settings.keyword_delete_empty"
    keyword_add_button: str = "settings.keyword_add_button"
    keyword_delete_button: str = "settings.keyword_delete_button"
    keyword_limit: str = "settings.keyword_limit"
    categories_title: str = "settings.categories_title"
    categories_empty: str = "settings.categories_empty"
    category_add_prompt: str = "settings.category_add_prompt"
    category_delete_prompt: str = "settings.category_delete_prompt"
    category_invalid: str = "settings.category_invalid"
    category_unknown: str = "settings.category_unknown"
    category_duplicate: str = "settings.category_duplicate"
    category_delete_invalid: str = "settings.category_delete_invalid"
    category_delete_empty: str = "settings.category_delete_empty"
    category_add_button: str = "settings.category_add_button"
    category_delete_button: str = "settings.category_delete_button"
    category_limit: str = "settings.category_limit"
    category_selected_mark: str = "settings.category_selected_mark"
    category_unselected_mark: str = "settings.category_unselected_mark"
    skill_watched_mark: str = "settings.skill_watched_mark"
    skill_unwatched_mark: str = "settings.skill_unwatched_mark"
    filters_title: str = "settings.filters_title"
    filters_body: str = "settings.filters_body"
    filter_on: str = "settings.filter_on"
    filter_off: str = "settings.filter_off"
    filter_bids_button: str = "settings.filter_bids_button"
    filter_remote_button: str = "settings.filter_remote_button"
    filter_premium_button: str = "settings.filter_premium_button"
    filter_personal_button: str = "settings.filter_personal_button"
    max_bid_prompt: str = "settings.max_bid_prompt"
    invalid_max_bid: str = "settings.invalid_max_bid"
    jobs_title: str = "settings.jobs_title"
    jobs_empty: str = "settings.jobs_empty"
    jobs_item: str = "settings.jobs_item"
    jobs_row_label: str = "settings.jobs_row_label"
    jobs_no_next_run: str = "settings.jobs_no_next_run"
    jobs_cancel_button: str = "settings.jobs_cancel_button"
    jobs_enable_button: str = "settings.jobs_enable_button"
    jobs_cancelled: str = "settings.jobs_cancelled"
    jobs_enabled: str = "settings.jobs_enabled"
    jobs_poll_name: str = "settings.jobs_poll_name"
    jobs_cleanup_row: str = "settings.jobs_cleanup_row"
    jobs_cleanup_name: str = "settings.jobs_cleanup_name"
    auto_scan_enabled: str = "settings.auto_scan_enabled"
    auto_scan_disabled: str = "settings.auto_scan_disabled"


SETTINGS_MESSAGES = SettingsMessages()
