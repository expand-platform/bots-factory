from dataclasses import dataclass


@dataclass
class CommaListValidator:
    """Parse comma-separated names and 1-based indexes for list CRUD."""

    min_length: int = 2
    max_length: int = 64
    max_items: int = 50

    def normalize(self, text: str) -> str | None:
        value = " ".join(text.strip().split())
        if not value:
            return None
        if len(value) < self.min_length or len(value) > self.max_length:
            return None
        return value

    def parse_names(self, text: str) -> tuple[str, ...] | None:
        names: list[str] = []
        seen: set[str] = set()
        has_token = False

        for part in text.split(","):
            if not part.strip():
                continue
            has_token = True
            normalized = self.normalize(part)
            if normalized is None:
                return None
            lowered = normalized.lower()
            if lowered in seen:
                continue
            seen.add(lowered)
            names.append(normalized)

        if not has_token:
            return None
        return tuple(names)

    def parse_indexes(self, text: str, list_size: int) -> tuple[int, ...] | None:
        if list_size <= 0:
            return None

        indexes: list[int] = []
        seen: set[int] = set()
        has_token = False

        for part in text.split(","):
            token = part.strip()
            if not token:
                continue
            has_token = True
            if not token.isdigit():
                return None
            number = int(token)
            if number < 1 or number > list_size:
                return None
            index = number - 1
            if index in seen:
                continue
            seen.add(index)
            indexes.append(index)

        if not has_token:
            return None
        return tuple(indexes)
