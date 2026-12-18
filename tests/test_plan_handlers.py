"""Tests for /plan admin handler chain and callback isolation."""

import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from bot_engine.data.Database import DB_ACTIONS
from bot_engine.database.TempStorage import STORAGE_VARIABLES, TEMP_STORAGE
from bot_engine.handlers.HandlerHelpers import HandlerHelpers
from bots.school_bot.bot.ButtonPrefixes import BUTTON_CALLBACK_PREFIXES
from bots.school_bot.handlers.helpers.AdminHandlerHelpers import AdminHandlerHelpers


class CallbackPrefixFilterTest(unittest.TestCase):
    def test_payment_listener_ignores_plan_update_callback(self):
        from bot_engine.handlers.SlashCommands import SlashCommandHanlders

        slash_commands = SlashCommandHanlders(
            database=MagicMock(),
            languages=MagicMock(),
            bot=MagicMock(),
            bot_config=MagicMock(),
        )
        slash_commands._Helpers.get_callback_prefix_from_slash_command = MagicMock(
            return_value="payment"
        )

        captured = {}

        def fake_register_handler(**kwargs):
            captured.update(kwargs)

        slash_commands.register_handler = fake_register_handler
        slash_commands._bot = MagicMock()
        slash_commands._storage = TEMP_STORAGE
        slash_commands.bot = MagicMock()
        slash_commands.bot._send_message = MagicMock()

        slash_commands.set_keyboard_listener(
            access_level=["admin"],
            current_state=MagicMock(),
            db_action=DB_ACTIONS.update_payment_status,
            slash_command_name="payment",
        )

        callback_filter = captured["callback_filter"]
        plan_call = SimpleNamespace(
            data=f"{BUTTON_CALLBACK_PREFIXES.plan_update}7485629177"
        )
        payment_call = SimpleNamespace(data="payment-✅ Student-7485629177")

        self.assertFalse(callback_filter(plan_call))
        self.assertTrue(callback_filter(payment_call))


class UpdatePlanDbActionTest(unittest.TestCase):
    def setUp(self):
        TEMP_STORAGE._dict.clear()

    def test_update_plan_returns_matched_count_when_value_unchanged(self):
        helpers = HandlerHelpers(
            _bot=MagicMock(),
            _database=MagicMock(),
            bot_config=MagicMock(),
        )
        admin_id = 331697498
        student_id = 7485629177
        plan_text = "Выбор нового проекта\n- ?"

        TEMP_STORAGE.save_to_dict(
            user_id=admin_id, key=STORAGE_VARIABLES.user_id, value=student_id
        )
        TEMP_STORAGE.save_to_dict(
            user_id=admin_id, key=STORAGE_VARIABLES.plan_text, value=plan_text
        )

        update_result = SimpleNamespace(matched_count=1, modified_count=0)
        helpers._database.update_one.return_value = update_result
        helpers._database._cache = MagicMock()

        result = helpers.perform_db_action(
            user_id=admin_id, db_action=DB_ACTIONS.update_plan
        )

        self.assertEqual(result, 1)
        helpers._database._cache.update_user.assert_called_once()


class PlanUpdateFlowTest(unittest.TestCase):
    def test_plan_update_resets_previous_sequence_before_edit(self):
        bot = MagicMock()
        bot._bot = MagicMock()
        admin_helpers = AdminHandlerHelpers(
            bot=bot,
            database=MagicMock(),
            messages={
                "plan_new": ["Впиши новый план по студенту"],
                "plan_edit": ["✍ Впиши обновлённый план"],
            },
            button_texts={},
            helpers=MagicMock(),
            slash_commands=MagicMock(),
        )
        admin_helpers.helpers.get_user_plan.return_value = ""

        call = SimpleNamespace(
            id="1",
            data=f"{BUTTON_CALLBACK_PREFIXES.plan_update}7485629177",
            from_user=SimpleNamespace(id=331697498),
            message=SimpleNamespace(chat=SimpleNamespace(id=331697498)),
        )
        state = MagicMock()

        admin_helpers._handle_plan_update(call, state)

        admin_helpers.slash_commands.finish_sequence.assert_called_once_with(state=state)
        bot._bot.set_state.assert_called_once()
        saved_user_id = TEMP_STORAGE.get_value(
            user_id=331697498, key=STORAGE_VARIABLES.user_id
        )
        self.assertEqual(saved_user_id, 7485629177)

        TEMP_STORAGE._dict.clear()


if __name__ == "__main__":
    unittest.main()
