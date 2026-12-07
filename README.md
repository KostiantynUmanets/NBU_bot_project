# NBU Currency Bot

A Telegram bot that shows official National Bank of Ukraine exchange rates and converts USD, EUR, CHF, JPY and GBP to hryvnia. The bot's interface is in Ukrainian.

## Screenshots

### Current rates

### Currency conversion

### Input validation

## Features
- Official rates from the NBU open API, cached for one hour
- Currency conversion to UAH
- Accepts both `99.50` and `99,50`
- Handles invalid input and NBU outages

## Tech stack
Python, python-telegram-bot, httpx, unittest

## Setup (Windows)
Requires Python 3.10 or newer. Get a bot token from [@BotFather](https://t.me/BotFather).

```
py -m venv venv
venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env
notepad .env
venv\Scripts\python bot.py
```

## Tests
```
venv\Scripts\python -m unittest
```