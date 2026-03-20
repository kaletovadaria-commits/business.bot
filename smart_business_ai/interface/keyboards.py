# smart_business_ai/interface/keyboards.py
"""
Клавиатуры для Smart Business AI (aiogram 3.x).

Функции (обязательные сигнатуры):
- main_menu()
- theory(items)
- tests(items)
- make_question_keyboard(options)
- profile()
- analytics()
- resources()

Возвращают ReplyKeyboardMarkup (as_markup(resize_keyboard=True)).
"""

from typing import Iterable, List
import logging

from aiogram.utils.keyboard import ReplyKeyboardBuilder
from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

logger = logging.getLogger(__name__)

# Точные тексты кнопок по ТЗ
BTN_THEORY = "📌 Это должен знать каждый предприниматель"
BTN_TESTS = "📝 Проверь себя"
BTN_IDEA = "💡 Моя идея и готовый бизнес план"
BTN_ANALYTICS = "🤖 Аналитика бизнес / AI"
BTN_PROFILE = "👤 Мой профиль"
BTN_RESOURCES = "⚠️ Без этой информация твой бизнес не выживет"
BTN_BACK = "⬅️ Главное меню"

def main_menu() -> ReplyKeyboardMarkup:
    """
    Главное меню: 6 основных кнопок.
    """
    kb = ReplyKeyboardBuilder()
    kb.row(KeyboardButton(text=BTN_THEORY), KeyboardButton(text=BTN_TESTS))
    kb.row(KeyboardButton(text=BTN_IDEA), KeyboardButton(text=BTN_ANALYTICS))
    kb.row(KeyboardButton(text=BTN_PROFILE), KeyboardButton(text=BTN_RESOURCES))
    return kb.as_markup(resize_keyboard=True)

def theory(items: Iterable[str]) -> ReplyKeyboardMarkup:
    """
    Динамическая клавиатура для теории.
    items: iterable названий блоков (строки)
    """
    kb = ReplyKeyboardBuilder()
    row = []
    for i, label in enumerate(items):
        row.append(KeyboardButton(text=str(label)))
        # раскладываем по 2 в ряд
        if len(row) == 2:
            kb.row(*row)
            row = []
    if row:
        kb.row(*row)
    kb.row(KeyboardButton(text=BTN_BACK))
    return kb.as_markup(resize_keyboard=True)

def tests(items: Iterable[str]) -> ReplyKeyboardMarkup:
    """
    Динамическая клавиатура для тестов.
    items: iterable строк (метки тестов, например 'Тест — Блок 1: ...').
    """
    kb = ReplyKeyboardBuilder()
    # используем 1 кнопку в ряду для удобства
    for label in items:
        kb.row(KeyboardButton(text=str(label)))
    kb.row(KeyboardButton(text=BTN_BACK))
    return kb.as_markup(resize_keyboard=True)

def make_question_keyboard(options: Iterable[str]) -> ReplyKeyboardMarkup:
    """
    Клавиатура с вариантами ответа.
    Каждая опция — отдельная кнопка; не добавляем кнопку 'назад' чтобы не ломать flow теста.
    """
    kb = ReplyKeyboardBuilder()
    for opt in options:
        kb.add(KeyboardButton(text=str(opt)))
    return kb.as_markup(resize_keyboard=True, one_time_keyboard=True)

def profile() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardBuilder()
    kb.row(KeyboardButton(text=BTN_BACK))
    return kb.as_markup(resize_keyboard=True)

def analytics() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardBuilder()
    kb.row(KeyboardButton(text="Анализ идеи"), KeyboardButton(text="Вычислить прибыль"))
    kb.row(KeyboardButton(text="Эластичность спроса"))
    kb.row(KeyboardButton(text=BTN_BACK))
    return kb.as_markup(resize_keyboard=True)

def resources() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardBuilder()
    kb.row(KeyboardButton(text="Подписаться на советы"))
    kb.row(KeyboardButton(text="🧠 Открытые вопросы"))
    kb.row(KeyboardButton(text=BTN_BACK))
    return kb.as_markup(resize_keyboard=True)