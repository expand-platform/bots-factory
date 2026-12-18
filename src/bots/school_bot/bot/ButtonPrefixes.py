from dataclasses import dataclass


@dataclass(frozen=True)
class ButtonCallbackPrefixes:
    plan_clear: str = "plan-clear-"
    plan_update: str = "plan-update-"


BUTTON_CALLBACK_PREFIXES = ButtonCallbackPrefixes()
