"""
Загрузка данных: теория, тесты, открытые вопросы.
Работает с файловой системой и Python-модулями.

Структура:
knowledge/
 ├── theory/block1.txt ...
 ├── tests/block1.py ...
 └── open_questions/*
"""

import os
import json
import logging
import importlib
from pathlib import Path

# Базовый путь проекта
BASE_DIR = Path(__file__).resolve().parent.parent

THEORY_DIR = BASE_DIR / "knowledge" / "theory"
TESTS_DIR = "smart_business_ai.knowledge.tests"
OPEN_Q_DIR = BASE_DIR / "knowledge" / "open_questions"

logging.basicConfig(level=logging.INFO)

# Названия блоков (СТРОГО как в ТЗ)
BLOCK_NAMES = [
    "Блок 1: Основы экономической науки",
    "Блок 2: Отличие индивидуального предпринимателя",
    "Блок 3: Анализ нормативных правовых актов",
    "Блок 4: Предпринимательство / открытие своего дела",
    "Блок 5: Практические инструменты предпринимателя",
    "Блок 6: Макроэкономика / экономика России",
    "Блок 7: Маркетинг для малого бизнеса",
    "Блок 8: Продажи и работа с клиентами",
    "Блок 9: Цифровые инструменты и соцсети",
]


# =========================
# 📘 THEORY
# =========================
def load_theory_blocks() -> dict:
    """
    Загружает теорию из файлов block1.txt ... block9.txt

    Returns:
        dict: { "Блок 1: ...": "текст" }
    """
    blocks = {}

    for i, name in enumerate(BLOCK_NAMES, start=1):
        file_path = THEORY_DIR / f"block{i}.txt"

        try:
            if file_path.exists():
                text = file_path.read_text(encoding="utf-8").strip()
                blocks[name] = text if text else "Теория пока не загружена."
            else:
                logging.warning(f"[THEORY] Файл не найден: {file_path}")
                blocks[name] = "Теория не загружена."

        except Exception as e:
            logging.error(f"[THEORY] Ошибка чтения {file_path}: {e}")
            blocks[name] = "Ошибка загрузки теории."

    logging.info(f"[THEORY] Загружено блоков: {len(blocks)}")
    return blocks


# =========================
# 📝 TESTS
# =========================
def load_tests() -> dict:
    """
    Загружает тесты из Python модулей:
    smart_business_ai.knowledge.tests.block1 ... block9

    Каждый модуль должен содержать:
    questions = [...]

    Returns:
        dict: { "Блок 1: ...": questions_list }
    """
    tests = {}

    for i, name in enumerate(BLOCK_NAMES, start=1):
        module_name = f"{TESTS_DIR}.block{i}"

        try:
            module = importlib.import_module(module_name)

            if hasattr(module, "questions") and isinstance(module.questions, list):
                tests[name] = module.questions
            else:
                logging.warning(f"[TESTS] Нет questions в {module_name}")
                tests[name] = []

        except Exception as e:
            logging.error(f"[TESTS] Ошибка импорта {module_name}: {e}")
            tests[name] = []

    logging.info(f"[TESTS] Загружено тестов: {len(tests)}")
    return tests


# =========================
# 💬 OPEN QUESTIONS
# =========================
def load_open_questions() -> list:
    """
    Загружает открытые вопросы из:
    - .txt
    - .json
    - .py

    Returns:
        list[dict]: [{"q": "..."}]
    """
    questions = []

    if not OPEN_Q_DIR.exists():
        logging.warning("[OPEN_Q] Папка не существует")
        return questions

    for file in OPEN_Q_DIR.iterdir():
        try:
            # TXT
            if file.suffix == ".txt":
                content = file.read_text(encoding="utf-8").strip()
                if content:
                    for line in content.split("\n"):
                        if line.strip():
                            questions.append({"q": line.strip()})

            # JSON
            elif file.suffix == ".json":
                data = json.loads(file.read_text(encoding="utf-8"))
                if isinstance(data, list):
                    questions.extend(data)

            # PY
            elif file.suffix == ".py":
                module_name = f"smart_business_ai.knowledge.open_questions.{file.stem}"
                module = importlib.import_module(module_name)

                if hasattr(module, "questions"):
                    questions.extend(module.questions)

        except Exception as e:
            logging.error(f"[OPEN_Q] Ошибка загрузки {file}: {e}")

    logging.info(f"[OPEN_Q] Загружено вопросов: {len(questions)}")
    return questions


# =========================
# 🔄 QUICK ACCESS (для теста)
# =========================
blocks = load_theory_blocks()
tests = load_tests()
open_questions = load_open_questions()