"""Офіційні курси НБУ: завантаження, кеш і конвертація."""

import time
from decimal import Decimal, InvalidOperation

import httpx

API_URL = "https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?json"
CURRENCIES = ("USD", "EUR", "CHF", "JPY", "GBP")
CACHE_SECONDS = 60 * 60
MAX_AMOUNT = Decimal("1000000000000")


class RatesUnavailable(Exception):
    """Не вдалося отримати курси від НБУ."""


def parse_rates(payload):
    """Повертає ({код: курс за 1 одиницю}, дата курсу) з відповіді API."""
    try:
        wanted = [item for item in payload if item["cc"] in CURRENCIES]
        rates = {item["cc"]: Decimal(str(item["rate"])) for item in wanted}
        date = wanted[0]["exchangedate"]
    except (KeyError, TypeError, IndexError, InvalidOperation) as error:
        raise RatesUnavailable("Неочікувана відповідь НБУ") from error
    if set(rates) != set(CURRENCIES):
        raise RatesUnavailable("У відповіді НБУ не всі валюти")
    return rates, date


class RatesCache:
    def __init__(self):
        self._data = None
        self._loaded_at = 0.0

    async def get(self):
        if self._data and time.monotonic() - self._loaded_at < CACHE_SECONDS:
            return self._data
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(API_URL)
                response.raise_for_status()
                data = parse_rates(response.json())
        except (httpx.HTTPError, ValueError) as error:
            raise RatesUnavailable("НБУ не відповідає") from error
        self._data = data
        self._loaded_at = time.monotonic()
        return data


def parse_amount(text):
    """'1 000,50' -> Decimal('1000.50'). Повертає None, якщо сума некоректна."""
    cleaned = text.replace(" ", "").replace(" ", "").replace(",", ".")
    try:
        amount = Decimal(cleaned)
    except InvalidOperation:
        return None
    if not amount.is_finite() or amount <= 0 or amount > MAX_AMOUNT:
        return None
    return amount
