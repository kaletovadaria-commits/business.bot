# smart_business_ai/core/ai_engine.py
"""
Лёгкий rule-based аналитический движок для идей.
Функция analyze_idea(text: str) -> dict возвращает:
{
  "summary": "...",
  "structure": "Структурированная"|"Неполная",
  "risks": [...],
  "potential": "низкий"|"средний"|"высокий",
  "recommendations": [...]
}

Модуль автономен и не требует внешних API. Есть точка подключения HOOK_OPENAI.
"""
from typing import List, Dict, Any
import logging
import re

logger = logging.getLogger("smart_business_ai.core.ai_engine")
logger.addHandler(logging.NullHandler())

# Флаги / настройки
HOOK_OPENAI = False  # если True — место для вызова внешнего API (не реализовано по умолчанию)
SUMMARY_LIMIT = 200  # максимум символов в summary (если нет точки)
SHORT_THRESHOLD_WORDS = 20  # если слов < этого — считаем описание неполным

# Ключевые маркеры для распознавания сильных/рисковых признаков
KEYWORD_MAP = {
    "инвест": "финансирование",
    "инвести": "финансирование",
    "инвестиции": "финансирование",
    "рынок": "рынок",
    "ai": "ai",
    "ml": "ml",
    "искусств": "ai",
    "машинн": "ml",
    "лиценз": "лицензирование",
    "монетиз": "монетизация",
    "подпис": "подписка",
    "маркет": "маркетинг",
    "прибыль": "прибыль",
    "маржа": "маржа",
    "конкуренц": "конкуренция",
    "регул": "регулирование",
    "логист": "логистика",
    "постав": "поставщики",
    "партн": "партнёры",
    "mvp": "mvp",
    "прототип": "mvp",
    "тест": "тестирование",
    "пользовател": "пользователи",
    "подписка": "подписка",
}


def _normalize_text(text: str) -> str:
    if not text:
        return ""
    # упрощённая нормализация: убрать лишние пробелы
    return re.sub(r"\s+", " ", text.strip())


def _first_sentence_or_truncate(text: str, limit: int = SUMMARY_LIMIT) -> str:
    """
    Берёт первую фразу (до точки) если она не слишком длинная,
    иначе — первые `limit` символов + "…".
    """
    if not text:
        return ""
    # попытаемся найти первую точку (или воскл./вопрос.)
    m = re.search(r"([^\n\.!?]*[\.!?])", text)
    if m:
        sent = m.group(0).strip()
        if len(sent) <= limit:
            return sent
        return sent[:limit].rstrip() + "…"
    # иначе truncate
    txt = text.strip()
    return txt[:limit].rstrip() + ("…" if len(txt) > limit else "")


def _find_keywords(text: str) -> List[str]:
    """Возвращает уникальный список обнаруженных тем/меток на базе KEYWORD_MAP."""
    t = text.lower()
    found = []
    for kw, tag in KEYWORD_MAP.items():
        if kw in t and tag not in found:
            found.append(tag)
    return found


def _assess_potential(found_tags: List[str]) -> str:
    """
    Простая эвристика потенциала:
      - high: есть ai/ml или есть финансирование + монетизация
      - medium: есть монетизация/подписка/рынок/прибыль
      - low: иначе
    """
    score = 0
    if "ai" in found_tags or "ml" in found_tags:
        score += 3
    if "финансирование" in found_tags:
        score += 2
    if "монетизация" in found_tags or "подписка" in found_tags or "прибыль" in found_tags:
        score += 1
    if "рынок" in found_tags:
        score += 1
    if score >= 4:
        return "высокий"
    if score >= 2:
        return "средний"
    return "низкий"


def _build_risks(text: str, tags: List[str]) -> List[str]:
    """
    Формирует список рисков по ключевым словам и по общим правилам.
    """
    risks = []
    t = text.lower()

    # техничесные риски: AI/ML — риск компетенций
    if "ai" in tags or "ml" in tags:
        risks.append("Нехватка компетенций в области AI/ML и сложность реализации модели.")

    # регуляторные
    if "лицензирование" in tags or "регулирование" in t or "лиценз" in t:
        risks.append("Регуляторные риски и требования по лицензированию.")

    # монетизация/финансы
    if "финансирование" in tags and "монетизация" not in tags:
        risks.append("Зависимость от внешних инвестиций без доказанной модели монетизации.")
    if "монетизация" in tags and "подписка" not in tags:
        # ok but check for clarity
        pass

    # рынок и конкуренция
    if "конкуренция" in t or "конкуренц" in t:
        risks.append("Высокая конкуренция в выбранной нише.")
    if "рынок" in tags and "уникальн" not in t and "употреб" not in t:
        risks.append("Неясность конкурентного преимущества на рынке.")

    # операционные риски
    if "логистика" in tags or "поставщики" in tags:
        risks.append("Операционные риски: поставки и логистика.")

    # короткое описание — риск непроработанности
    word_count = len(text.split())
    if word_count < SHORT_THRESHOLD_WORDS:
        risks.insert(0, "Недостаточная проработка идеи — описание слишком короткое для оценки.")

    # если риски пустые, добавить общие
    if not risks:
        risks = ["Неопределённость спроса на рынке.", "Недостаток доказательств жизнеспособности (MVP/тестирование)."]

    # убрать дубли
    seen = []
    out = []
    for r in risks:
        if r not in seen:
            out.append(r)
            seen.append(r)
    return out


def _build_recommendations(text: str, tags: List[str]) -> List[str]:
    """
    Формирует практические шаги для старта и проверки гипотез.
    Всегда возвращает 3–6 пунктов (основные 3 шага + дополнения).
    """
    recs = []

    # Базовые три шага
    recs.append("1) Провести быстрый анализ спроса: интервью с 10 целевыми клиентами (customer discovery).")
    recs.append("2) Сделать MVP (минимально жизнеспособный продукт) и запустить тестовую воронку.")
    recs.append("3) Составить простую финансовую модель: выручка, себестоимость, точка безубыточности.")

    # Если AI/ML — добавить шаги по данным
    if "ai" in tags or "ml" in tags:
        recs.append("4) Оценить доступные данные и компетенции: собрать пример данных и протестировать простую модель.")
        recs.append("5) Оценить требования к инфраструктуре и стоимости обучений/инференса.")

    # Если есть упоминание финансирования — шаг о финансовой модели
    if "финансирование" in tags:
        recs.append("6) Подготовить краткую презентацию (one-pager) и финансовый план для переговоров с инвесторами.")

    # Уникальные рекомендации для подписки / монетизации
    if "подписка" in tags:
        recs.append("7) Тестировать модель подписки на небольшой выборке клиентов (A/B тесты цен).")

    # Ограничим количество рекомендаций для компактности
    if len(recs) > 6:
        # оставим первые 6, но аккуратно переформатируем номера
        recs = recs[:6]

    # очистка и нумерация на всякий случай (чтобы гарантировать последовательность)
    clean = []
    for i, r in enumerate(recs, start=1):
        # удалим уже существующие ведущие номера
        rr = re.sub(r"^\s*\d+\)\s*", "", r).strip()
        clean.append(f"{i}) {rr}")

    return clean


def analyze_idea(text: str) -> Dict[str, Any]:
    """
    Главная функция: анализирует текст идеи и возвращает словарь.
    """
    try:
        text_norm = _normalize_text(text)
        summary = _first_sentence_or_truncate(text_norm)
        tags = _find_keywords(text_norm)
        potential = _assess_potential(tags)
        risks = _build_risks(text_norm, tags)
        recommendations = _build_recommendations(text_norm, tags)
        structure = "Структурированная" if len(text_norm.split()) >= SHORT_THRESHOLD_WORDS else "Неполная"

        result = {
            "summary": summary,
            "structure": structure,
            "risks": risks,
            "potential": potential,
            "recommendations": recommendations,
        }

        # Hook для внешней аналитики (если нужно) — не реализуем вызов по умолчанию.
        if HOOK_OPENAI:
            logger.info("HOOK_OPENAI=True — точка расширения (не реализован вызов).")
            # Здесь можно добавить вызов внешнего API и объединить результаты
            # пример (не выполняется):
            # external = call_openai_analysis(text)
            # result['external'] = external

        return result

    except Exception as e:
        logger.exception("Ошибка в analyze_idea: %s", e)
        # аккуратный fallback
        return {
            "summary": "",
            "structure": "Неполная",
            "risks": ["Ошибка при анализе идеи."],
            "potential": "низкий",
            "recommendations": ["Повтори запрос позже."],
        }