from datetime import datetime
from zoneinfo import ZoneInfo


class DateTimeZones:
    """Wall-clock time helpers. Railway is UTC — use a ZoneInfo, not a hardcoded +3h."""

    EUROPE_KYIV = ZoneInfo("Europe/Kyiv")
    WEEKDAYS = frozenset({0, 1, 2, 3, 4})

    @classmethod
    def now(cls, timezone: ZoneInfo | None = None) -> datetime:
        return datetime.now(timezone or cls.EUROPE_KYIV)

    @classmethod
    def to_local(
        cls,
        when: datetime,
        *,
        timezone: ZoneInfo | None = None,
    ) -> datetime:
        tz = timezone or cls.EUROPE_KYIV
        if when.tzinfo is None:
            when = when.replace(tzinfo=tz)
        return when.astimezone(tz)

    @classmethod
    def parse_iso(
        cls,
        raw: str,
        *,
        timezone: ZoneInfo | None = None,
    ) -> datetime | None:
        tz = timezone or cls.EUROPE_KYIV
        value = raw.strip()
        if not value:
            return None
        if value.endswith("Z"):
            value = value[:-1] + "+00:00"
        try:
            parsed = datetime.fromisoformat(value)
        except ValueError:
            return None
        if parsed.tzinfo is None:
            return parsed.replace(tzinfo=tz)
        return parsed

    @classmethod
    def is_today(
        cls,
        raw: str,
        *,
        now: datetime | None = None,
        timezone: ZoneInfo | None = None,
    ) -> bool | None:
        """True if ISO timestamp is today in timezone, False if older, None if unparseable."""
        tz = timezone or cls.EUROPE_KYIV
        parsed = cls.parse_iso(raw, timezone=tz)
        if parsed is None:
            return None
        current = cls.to_local(now, timezone=tz) if now else cls.now(tz)
        return cls.to_local(parsed, timezone=tz).date() == current.date()

    @classmethod
    def is_working_hours(
        cls,
        *,
        start_hour: int,
        end_hour: int,
        now: datetime | None = None,
        timezone: ZoneInfo | None = None,
        work_days: frozenset[int] | set[int] | None = None,
    ) -> bool:
        tz = timezone or cls.EUROPE_KYIV
        current = cls.to_local(now, timezone=tz) if now else cls.now(tz)
        days = work_days if work_days is not None else cls.WEEKDAYS
        if current.weekday() not in days:
            return False
        return start_hour <= current.hour < end_hour
