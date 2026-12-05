import inspect
import json
import logging
from datetime import datetime
import pandas as pd
from typing import Dict, Any
from pathlib import Path

from reports import spending_by_category
from services import simple_search, get_beneficial_cashback_categories
from utils import (get_greeting, get_operations_excel, get_data_range, get_currency_rates, get_stock_prices,
                   get_top_five_transactions)
from views import analyze_data

# Настройка логирования
from logger_settings import get_logger
from decorators import log

BASEDIR = Path(__file__).parent.resolve()
file_path = str(BASEDIR / "data" / "operations.xlsx")

logger = get_logger()


@log()
def main_page(data_user: str = None) -> None | Dict[Any, Any] | Dict[str, Any]:
    """ Функция, связывающая все задачи проекта.
    Функция для страницы «Главная» принимает на вход строку с датой и временем в формате YYYY-MM-DD HH:MM:SS,
    если дата пользователем не задана, то по умолчанию текущая дата и время.
    Функция для страницы «Главная» возвращает корректный JSON-ответ согласно ТЗ
    :param data_user: строка с датой и временем в формате YYYY-MM-DD HH:MM:SS, по умолчанию текущая дата
    :return: словарь
    """

    # Получаем имя текущей функции
    func_name = inspect.currentframe().f_code.co_name
    print("Функция для запуска всего проекта")

    logger.info(f'Начала выполняться функция "{func_name}"')

    try:
        if data_user is None:
            data_user = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(data_user)

        # Период с начала месяца по заданную пользователем дату
        period = get_data_range(date_str, data_range)

        # Список транзакций за заданный период формата ["01.05.2020", "20.05.2020"]
        list_of_transactions = get_operations_excel(path_to_file="data/operations.xlsx", time_period=period)

        # Проверяем пустой ли список
        if not list_of_transactions:
            logger.info(f'Функция "{func_name}" возвратила пустой JSON-ответ, нет транзакций за заданный период')
            print(f'Функция "{func_name}" возвратила пустой JSON-ответ, нет транзакций за заданный период')
            return {}

        else:
            # Приветствие
            greeting = get_greeting()

            # По каждой карте (последние 4 цифры карты, общая сумма расходов, кешбэк (1 рубль на каждые 100 рублей):
            cards = get_data_card(list_of_transactions)

            # Топ-5 транзакций по сумме платежа
            top_transactions = get_top_five_transactions(list_of_transactions)

            # Курс валют
            currency_rates = get_currency_rates("RUB")

            # Стоимость акций из S&P500
            stock_prices = get_stock_prices()

            logger.info(f'Функция "{func_name}" возвратила JSON-ответ')

            return {
                "greeting": greeting,
                "cards": cards,
                "top_transactions": top_transactions,
                "currency_rates": currency_rates,
                "stock_prices": stock_prices
            }

    except Exception as ex:
        logger.info(f'Функция "{func_name}" возвратила ошибку общее исключение: {ex}')
        print(f'Функция "{func_name}" возвратила ошибку общее исключение:{ex}')


if __name__ == '__main__':
    print("\nГЛАВНАЯ СТРАНИЦА\n")
    main_page()

    logging.basicConfig(level=logging.INFO)

    data_time = pd.Timestamp("01.10.2026 00:00:00")

    transactions = [
        {"date": "01.10.2026", "amount": -1500, "category": "Еда"},
        {"date": "05.10.2026", "amount": -2000, "category": "Транспорт"},
        {"date": "10.10.2026", "amount": -3000, "category": "Наличные"},
        {"date": "12.10.2026", "amount": -1000, "category": "Развлечения"},
        {"date": "15.10.2026", "amount": -500, "category": "Еда"},
        {"date": "16.10.2026", "amount": +55000, "category": "Пополнение счёта"},
    ]

    print("\nСервисы.Простой поиск\n")
    search_str = input('Введите строку поиска: ')
    simple_search(file_path, search_str)

    print("\nОТЧЕТЫ\n")
    spending_by_category(pd.read_excel("data/operations.xlsx"), 'Фастфуд', '11.10.2026')

    result = get_beneficial_cashback_categories(transactions, 2026, 10)
    print(result)

    # Вызов функции
    data = {
        "Дата операции": pd.to_datetime(["2021-12-31 16:44:00", "2021-12-31 16:42:04", "2021-12-31 16:39:04"]),
        "Сумма операции": [-160.89, -64.00, -118.12],
        "Категория": ["Супермаркеты", "Переводы", "Каршеринг"],
        }
    transactions_df = pd.DataFrame(data)
    transactions_df.to_excel("data/operations.xlsx", index=False)

    result = spending_by_category(transactions_df, "Переводы")
    print(result)

    # Вызов функции анализа данных к веб-странице События
    result = analyze_data(date_str="31.12.2021 16:44:00", data_range="M")
    print(json.dumps(result, ensure_ascii=False, indent=4))
