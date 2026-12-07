import unittest
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock, patch

from telegram.ext import ConversationHandler

import bot
from nbu import RatesUnavailable, parse_amount, parse_rates

PAYLOAD = [
    {"cc": code, "rate": rate, "exchangedate": "01.01.2030"}
    for code, rate in [("USD", 40), ("EUR", 45), ("CHF", 48), ("JPY", 0.25), ("GBP", 52)]
]


def message(text):
    update = MagicMock()
    update.message.text = text
    update.message.reply_text = AsyncMock()
    return update


class ParsingTests(unittest.TestCase):
    def test_amount(self):
        self.assertEqual(parse_amount("1 000,50"), Decimal("1000.50"))
        for bad in ("abc", "-5", "0", "nan", "inf", "1e100"):
            self.assertIsNone(parse_amount(bad), bad)

    def test_rates(self):
        rates, date = parse_rates(PAYLOAD)
        self.assertEqual(rates["JPY"], Decimal("0.25"))
        self.assertEqual(date, "01.01.2030")

    def test_broken_response(self):
        for bad in ([], {"error": 1}, PAYLOAD[:2]):
            with self.assertRaises(RatesUnavailable):
                parse_rates(bad)


class DialogTests(unittest.IsolatedAsyncioTestCase):
    async def test_jpy_conversion_ends_dialog(self):
        context = MagicMock(user_data={"currency": "JPY"})
        update = message("1000")
        with patch.object(bot.cache, "get", AsyncMock(return_value=parse_rates(PAYLOAD))):
            state = await bot.convert(update, context)
        self.assertEqual(state, ConversationHandler.END)
        self.assertIn("250.00 UAH", update.message.reply_text.call_args.args[0])

    async def test_nbu_down(self):
        context = MagicMock(user_data={"currency": "USD"})
        update = message("5")
        with patch.object(bot.cache, "get", AsyncMock(side_effect=RatesUnavailable)):
            await bot.convert(update, context)
        self.assertEqual(update.message.reply_text.call_args.args[0], bot.UNAVAILABLE)

    def test_conversation_builds(self):
        bot.build_conversation()


if __name__ == "__main__":
    unittest.main()
