# NBU Currency Bot

A Telegram bot that shows official National Bank of Ukraine exchange rates and converts USD, EUR, CHF, JPY and GBP to hryvnia. The bot's interface is in Ukrainian.

## Screenshots

### Current rates
<img width="1300" height="362" alt="Screenshot_7" src="https://github.com/user-attachments/assets/52ff2fd0-dfa2-4437-bc72-02ba5b9ec239" />

### Currency conversion
<img width="1310" height="632" alt="Screenshot_3" src="https://github.com/user-attachments/assets/cee72e57-03a8-4d20-9969-bee22d1f613c" />

### Input validation
<img width="1251" height="343" alt="Screenshot_2" src="https://github.com/user-attachments/assets/620c0081-e99f-491a-8e11-81575a22cd72" />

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
