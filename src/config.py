import json
import os
from pathlib import Path
import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()
api_key_exchange = os.getenv('api_key_exchange')
api_key_stocks = os.getenv('api_key_stocks')

ROOT_DIR = os.path.dirname(__file__)
LOGS_DIR = os.path.join(ROOT_DIR, 'logs')
DATA_DIR = os.path.join(ROOT_DIR, 'data')
file_path = os.path.join(DATA_DIR, 'operations.xlsx')
file_path1 = os.path.join(DATA_DIR, 'user_settings.json')


BASE_DIR = Path(__file__).parent.resolve()
EXCEL_PATH = BASE_DIR.joinpath('data/operations.xlsx')
JSON_PATH = BASE_DIR.joinpath('data/user_settings.json')
LOG_PATH = BASE_DIR.joinpath('logs/app.log')
REPORTS_PATH = BASE_DIR.joinpath('logs/reports.json')

API_KEY_PRICE = json.loads(os.getenv("PRICE"))
API_KEY_STOCK = os.getenv("STOCK")


settings = {
    "user_currencies": ["USD", "EUR"],
    "user_stocks": ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"],
}
currency_list = []
currency_stock = []


# Проверяем существование файла
if not os.path.exists(file_path):
    raise FileNotFoundError(f"Файл не найден: {file_path}")

# Читаем данные из Excel
filtered_data = pd.read_excel(file_path)

operations_path = os.path.join(DATA_DIR, 'operations.xlsx')
pd.read_excel(operations_path)


@log()
def get_current_price(currency):
    url = f"https://api.apilayer.com/exchangerates_data/convert?to=RUB&from={currency}&amount=1"

    response = requests.request("GET", url, headers=API_KEY_PRICE)

    user_currencies = response.json()["query"]["from"]
    price = response.json()["info"]["rate"]
    price = round(price, 2)

    return {"currency": user_currencies, "rate": price}


# print(get_current_price('USD'))


@log()
def add_to_list():
    for currency in settings["user_currencies"]:
        currency_list.append(get_current_price(currency))
    return currency_list


# print(add_to_list())


@log()
def get_current_stock(settings):
    url = f"https://financialmodelingprep.com/api/v3/stock/list?apikey={API_KEY_STOCK}"

    response = requests.request("GET", url)

    result = response.json()

    for stock in result:
        for my_stock in settings["user_stocks"]:
            if stock["symbol"] == my_stock:
                currency_stock.append(
                    {"stock": stock["symbol"], "price": stock["price"]}
                )
    return currency_stock


# print(get_current_stock(settings))
