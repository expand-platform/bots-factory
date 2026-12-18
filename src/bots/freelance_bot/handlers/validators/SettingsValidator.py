from dataclasses import dataclass


@dataclass
class SettingsValidator:
    min_poll_interval_minutes: int = 1
    max_poll_interval_minutes: int = 24 * 60
    min_max_bid_count: int = 1
    max_max_bid_count: int = 500

    def parse_poll_interval(self, text: str) -> int | None:
        stripped = text.strip()
        if not stripped.isdigit():
            return None
        minutes = int(stripped)
        if not self.min_poll_interval_minutes <= minutes <= self.max_poll_interval_minutes:
            return None
        return minutes

    def parse_work_hours(self, text: str) -> tuple[int, int] | None:
        normalized = text.strip().replace(" ", "")
        if "-" not in normalized:
            return None

        start_raw, end_raw = normalized.split("-", 1)
        if not start_raw.isdigit() or not end_raw.isdigit():
            return None

        start_hour = int(start_raw)
        end_hour = int(end_raw)
        if not (0 <= start_hour <= 23 and 1 <= end_hour <= 24):
            return None
        if start_hour >= end_hour:
            return None
        return start_hour, end_hour

    def parse_max_bid_count(self, text: str) -> int | None:
        stripped = text.strip()
        if not stripped.isdigit():
            return None
        max_bid_count = int(stripped)
        if not self.min_max_bid_count <= max_bid_count <= self.max_max_bid_count:
            return None
        return max_bid_count
