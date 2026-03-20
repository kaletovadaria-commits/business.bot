# smart_business_ai/interface/telegram.py
"""
Главный интерфейс бота (aiogram 3.x).

Запуск:
  python -m smart_business_ai.interface.telegram

Задачи:
 - Загрузка теории, тестов, открытых вопросов (через data.loader)
 - Работа с DB (через db.Database)
 - Обработка /start и всех кнопок
 - Тесты: последовательные вопросы, подсчёт очков, сохранение в БД
 - Идеи: ввод текста, analyze_idea, сохранение в DB
 - Аналитика: прибыль, эластичность, быстрый анализ идеи
 - Профиль: сбор статистики по DB
"""

import os
import asyncio
import logging
import json
from typing import Dict, Any, List, Optional, Iterable

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message

# локальные модули (ожидаются в проекте)
from smart_business_ai.db.db import Database
from smart_business_ai.data.loader import load_theory_blocks, load_tests, load_open_questions
from smart_business_ai.core.ai_engine import analyze_idea
from smart_business_ai.interface.keyboards import (
    main_menu, theory as kb_theory, tests as kb_tests,
    make_question_keyboard, profile as kb_profile,
    analytics as kb_analytics, resources as kb_resources
)
from smart_business_ai.interface.strings import STRINGS

# ----------------------------
# Логирование
# ----------------------------
LOG_DIR = os.path.join(os.path.dirname(__file__), "..", "logs")
os.makedirs(LOG_DIR, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(os.path.join(LOG_DIR, "bot_full.log"), encoding="utf-8")
    ]
)
logger = logging.getLogger("smart_business_ai.telegram")

# ----------------------------
# Token: из окружения или config (опционально)
# ----------------------------
TOKEN = os.getenv("TELEGRAM_TOKEN")
if not TOKEN:
    try:
        from smart_business_ai.config import BOT_TOKEN
        TOKEN = BOT_TOKEN
    except Exception:
        TOKEN = None

if not TOKEN:
    logger.warning("TELEGRAM_TOKEN не задан. Бот не запустится без токена.")

# ----------------------------
# Инициализация DB и загрузка данных
# ----------------------------
# Database должен обеспечивать методы описанные в ТЗ.
db = Database()

# loader должен возвращать ожидаемые структуры
theory_blocks: Dict[str, str] = load_theory_blocks() or {}
tests_data_raw = load_tests() or {}    # raw loader output
open_questions_list: List[Any] = load_open_questions() or []

# нормализуем тесты к форме: tests_data[test_name] = {"questions":[...]}
def normalize_tests(raw: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    normalized: Dict[str, Dict[str, Any]] = {}
    for key, val in raw.items():
        if isinstance(val, dict) and "questions" in val and isinstance(val["questions"], list):
            normalized[key] = {"questions": val["questions"]}
            continue
        if isinstance(val, list):
            normalized[key] = {"questions": val}
            continue
        logger.warning("Нестандартный формат теста %s, приводим к пустому", key)
        normalized[key] = {"questions": []}
    return normalized

tests_data = normalize_tests(tests_data_raw)

# Чтобы избежать коллизий названий (теория vs тесты),
# представляем тесты пользователю как метки "Тест — {test_name}"
TEST_LABEL_TO_NAME: Dict[str, str] = {}
TEST_LABELS: List[str] = []

def build_test_labels(test_names: Iterable[str]) -> None:
    global TEST_LABEL_TO_NAME, TEST_LABELS
    TEST_LABEL_TO_NAME = {}
    TEST_LABELS = []
    for name in test_names:
        label_base = f"Тест — {name}"
        label = label_base
        cnt = 1
        while label in TEST_LABEL_TO_NAME:
            label = f"{label_base} ({cnt})"
            cnt += 1
        TEST_LABEL_TO_NAME[label] = name
        TEST_LABELS.append(label)

build_test_labels(list(tests_data.keys()))

# ----------------------------
# aiogram init
# ----------------------------
bot: Optional[Bot] = Bot(token=TOKEN) if TOKEN else None
dp = Dispatcher()

# in-memory states: chat_id -> state dict
# state example:
# {"mode":"test","test":"Блок 1","index":0,"score":0,"questions":[...],"user_id":123}
user_state: Dict[int, Dict[str, Any]] = {}

# ----------------------------
# Utilities
# ----------------------------
def chunk_text(text: str, chunk_size: int = 3800) -> List[str]:
    if not text:
        return []
    return [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]

def safe_get_user_id(telegram_id: str) -> int:
    rec = db.get_user(str(telegram_id))
    if rec and "id" in rec:
        try:
            return int(rec["id"])
        except Exception:
            pass
    return db.add_user(str(telegram_id), name="", username=None)

def pretty_json(d: dict) -> str:
    return json.dumps(d, ensure_ascii=False, indent=2)

# ----------------------------
# /start handler
# ----------------------------
@dp.message(CommandStart())
async def cmd_start(message: Message):
    try:
        u = message.from_user
        db_uid = db.add_user(str(u.id), u.full_name or u.username or "", username=u.username)
        db.save_message(db_uid, "/start")
        greeting = STRINGS.get("start",
                               "Привет, {user_first_name}! 👋\nЯ — Smart Business AI — мини-информационная система.").format(
            user_first_name=u.first_name or "",
            creators="Дашкалет, Зося и Яськинс"
        )
        await message.answer(greeting, reply_markup=main_menu())
        logger.info("User /start: telegram=%s db=%s", u.id, db_uid)
    except Exception:
        logger.exception("Error in /start")
        try:
            await message.answer("Произошла ошибка при старте. Попробуйте позже.")
        except Exception:
            pass

# ----------------------------
# Main menu static handlers
# ----------------------------
@dp.message(F.text == "📌 Это должен знать каждый предприниматель")
async def menu_theory(message: Message):
    try:
        keys = list(theory_blocks.keys())
        if not keys:
            await message.answer("Материалы по теории пока не загружены.", reply_markup=main_menu())
            return
        await message.answer(STRINGS.get("choose_block", "Выбери блок:"), reply_markup=kb_theory(keys))
    except Exception:
        logger.exception("menu_theory error")
        await message.answer("Ошибка при открытии теории.", reply_markup=main_menu())

@dp.message(F.text == "📝 Проверь себя")
async def menu_tests(message: Message):
    try:
        # rebuild labels in runtime in case tests changed
        build_test_labels(list(tests_data.keys()))
        if not TEST_LABELS:
            await message.answer("Тесты пока не загружены.", reply_markup=main_menu())
            return
        await message.answer(STRINGS.get("choose_test", "Выбери тест:"), reply_markup=kb_tests(TEST_LABELS))
    except Exception:
        logger.exception("menu_tests error")
        await message.answer("Ошибка при открытии тестов.", reply_markup=main_menu())

@dp.message(F.text == "💡 Моя идея и готовый бизнес план")
async def menu_idea(message: Message):
    chat = message.chat.id
    user_state[chat] = {"mode": "idea"}
    await message.answer(STRINGS.get("prompt_idea", "Опиши свою бизнес-идею:"), reply_markup=None)

@dp.message(F.text == "🤖 Аналитика бизнес / AI")
async def menu_analytics(message: Message):
    await message.answer("Выбери инструмент:", reply_markup=kb_analytics())

@dp.message(F.text == "👤 Мой профиль")
async def menu_profile(message: Message):
    try:
        rec = db.get_user(str(message.from_user.id))
        if rec and "id" in rec:
            uid = int(rec["id"])
        else:
            uid = db.add_user(str(message.from_user.id), message.from_user.full_name or "", username=message.from_user.username)
        rows = db.fetchall("SELECT COUNT(*) as cnt FROM messages WHERE user_id=? AND message_text LIKE ?", (uid, "opened_block:%"))
        opened_blocks_count = rows[0]["cnt"] if rows else 0
        user_tests = db.get_user_tests(uid) or []
        tests_count = len(user_tests)
        best_score = max([t.get("score", 0) for t in user_tests], default=0)
        ideas = db.get_user_ideas(uid) or []
        ideas_count = len(ideas)

        last_acts = []
        if user_tests:
            last_acts.append(f"Тест: {user_tests[0].get('test_name')} {user_tests[0].get('score')}/{user_tests[0].get('total')}")
        if ideas:
            last_acts.append(f"Идея: {ideas[0].get('idea_text')[:50]}...")

        profile_text = STRINGS.get("profile",
                                   "📂 Профиль: {name}\n\nПройдено блоков: {blocks}\nПройдённых тестов: {tests} (лучший: {best})\nСохранённых идей: {ideas}").format(
            name=message.from_user.full_name or message.from_user.username or "",
            blocks=opened_blocks_count,
            tests=tests_count,
            best=best_score,
            ideas=ideas_count
        )
        if last_acts:
            profile_text += "\n\nПоследние активности:\n" + "\n".join("• " + a for a in last_acts[:5])

        await message.answer(profile_text, reply_markup=kb_profile())
    except Exception:
        logger.exception("menu_profile error")
        await message.answer("Ошибка формирования профиля.", reply_markup=kb_profile())

@dp.message(F.text == "⚠️ Без этой информация твой бизнес не выживет")
async def menu_resources(message: Message):
    await message.answer(STRINGS.get("resources", "Ресурсы:"), reply_markup=kb_resources())

@dp.message(F.text == "⬅️ Главное меню")
async def back_to_main(message: Message):
    user_state.pop(message.chat.id, None)
    await message.answer("Возврат в главное меню.", reply_markup=main_menu())

# ----------------------------
# Small analytics handlers (must be before generic handler)
# ----------------------------
@dp.message(F.text == "Анализ идеи")
async def analytics_set_idea(message: Message):
    user_state[message.chat.id] = {"mode": "analytics_idea"}
    await message.answer("Отправь текст идеи для быстрого аналитического обзора:")

@dp.message(F.text == "Вычислить прибыль")
async def analytics_set_profit(message: Message):
    user_state[message.chat.id] = {"mode": "profit"}
    await message.answer(STRINGS.get("prompt_profit", "Введи через запятую: выручка, себестоимость\nПример: 120000, 80000"))

@dp.message(F.text == "Эластичность спроса")
async def analytics_set_elastic(message: Message):
    user_state[message.chat.id] = {"mode": "elastic"}
    await message.answer(STRINGS.get("prompt_elastic", "Введи: Q0, P0, Q1, P1\nПример: 100, 10, 90, 11"))

@dp.message(F.text == "Подписаться на советы")
async def subscribe_resources(message: Message):
    try:
        uid = safe_get_user_id(str(message.from_user.id))
        db.save_message(uid, "subscribed_to_daily_tips")
        await message.answer("Отлично — вы подписаны на ежедневные советы (автосенд не реализован).", reply_markup=main_menu())
    except Exception:
        logger.exception("subscribe_resources error")
        await message.answer("Не удалось подписать.", reply_markup=main_menu())

@dp.message(F.text == "🧠 Открытые вопросы")
async def open_questions_handler(message: Message):
    try:
        if not open_questions_list:
            await message.answer("Открытые вопросы пока не загружены.", reply_markup=main_menu())
            return
        items = open_questions_list[:10]
        text = "Открытые вопросы:\n\n" + "\n\n".join([f"{i+1}. {q if isinstance(q,str) else json.dumps(q, ensure_ascii=False)}" for i,q in enumerate(items)])
        await message.answer(text, reply_markup=main_menu())
    except Exception:
        logger.exception("open_questions_handler error")
        await message.answer("Ошибка при показе открытых вопросов.", reply_markup=main_menu())

# ----------------------------
# Dynamic handlers: tests (labels) & theory blocks
# ----------------------------
# Register test labels handler - these labels have prefix "Тест — "
if TEST_LABELS:
    @dp.message(lambda m: m.text in TEST_LABELS)
    async def handle_test_label(message: Message):
        label = message.text
        real_name = TEST_LABEL_TO_NAME.get(label)
        if not real_name:
            await message.answer("Неизвестный тест.", reply_markup=main_menu())
            return
        test_obj = tests_data.get(real_name, {})
        qs = test_obj.get("questions", []) if isinstance(test_obj, dict) else []
        if not qs:
            await message.answer("Тест пока пуст или повреждён.", reply_markup=main_menu())
            return
        chat = message.chat.id
        uid = safe_get_user_id(str(message.from_user.id))
        user_state[chat] = {
            "mode": "test",
            "test": real_name,
            "index": 0,
            "score": 0,
            "user_id": uid,
            "questions": qs
        }
        await message.answer(STRINGS.get("test_intro", "Тест: {test_name}\nУ тебя будет {n} вопросов.").format(test_name=real_name, n=len(qs)))
        q = qs[0]
        if not isinstance(q, dict) or "q" not in q or "options" not in q:
            await message.answer("Ошибка формата вопроса.", reply_markup=main_menu())
            user_state.pop(chat, None)
            return
        await message.answer(q["q"], reply_markup=make_question_keyboard(q.get("options", [])))
else:
    logger.info("No test labels to register (TEST_LABELS empty).")

# Register theory block handler (exact matches)
if theory_blocks:
    THEORY_KEYS = list(theory_blocks.keys())
    @dp.message(lambda m: m.text in THEORY_KEYS)
    async def handle_theory_block(message: Message):
        key = message.text
        content = theory_blocks.get(key, "")
        if not content:
            await message.answer("Теория не загружена.", reply_markup=main_menu())
            return
        try:
            uid = safe_get_user_id(str(message.from_user.id))
            db.save_message(uid, f"opened_block:{key}")
        except Exception:
            logger.exception("Failed to save opened block event")
        for part in chunk_text(content, 3800):
            await message.answer(f"📘 {key}\n\n{part}")
        await message.answer(STRINGS.get("block_done", "Готово ✅"), reply_markup=main_menu())
else:
    logger.info("No theory blocks to register.")

# ----------------------------
# Generic stateful handler (must be last to allow above handlers to receive messages first)
# ----------------------------
@dp.message()
async def handle_stateful_messages(message: Message):
    chat = message.chat.id
    state = user_state.get(chat)
    text = (message.text or "").strip()

    if not state:
        # nothing to do; suggest main menu
        await message.answer(STRINGS.get("fallback", "Не понял — используй меню."), reply_markup=main_menu())
        return

    mode = state.get("mode")

    # ---------- TEST processing ----------
    if mode == "test":
        try:
            qs = state.get("questions", [])
            idx = state.get("index", 0)
            if idx >= len(qs):
                await message.answer("Ошибка состояния теста.", reply_markup=main_menu())
                user_state.pop(chat, None)
                return
            q = qs[idx]
            opts = q.get("options", [])
            if not isinstance(opts, list) or not opts:
                await message.answer("Ошибка формата вопроса.", reply_markup=main_menu())
                user_state.pop(chat, None)
                return
            if text not in opts:
                await message.answer("Пожалуйста, отвечай через кнопки с вариантами.", reply_markup=make_question_keyboard(opts))
                return
            chosen_idx = opts.index(text)
            correct_idx = q.get("answer")
            if isinstance(correct_idx, int) and chosen_idx == correct_idx:
                state["score"] = state.get("score", 0) + 1
                await message.answer(STRINGS.get("correct", "✅ Верно — молодец!"))
            else:
                correct_text = opts[correct_idx] if isinstance(correct_idx, int) and 0 <= correct_idx < len(opts) else "—"
                explanation = q.get("explanation", "")
                msg = STRINGS.get("wrong", "❌ Неверно. Правильный ответ: «{correct}»").format(correct=correct_text)
                if explanation:
                    msg += f"\nКоротко: {explanation}"
                await message.answer(msg)
            # next
            state["index"] = idx + 1
            if state["index"] < len(qs):
                next_q = qs[state["index"]]
                await message.answer(next_q["q"], reply_markup=make_question_keyboard(next_q.get("options", [])))
                return
            # finished
            score = state.get("score", 0)
            total = len(qs)
            try:
                db.save_test_result(state.get("user_id"), state.get("test"), score, total)
            except Exception:
                logger.exception("Failed to save test_result")
            await message.answer(STRINGS.get("test_finished", "Тест завершён — {score}/{total}").format(score=score, total=total), reply_markup=main_menu())
        except Exception:
            logger.exception("Error while processing test answer")
            await message.answer("Ошибка при обработке ответа теста.", reply_markup=main_menu())
        finally:
            user_state.pop(chat, None)
        return

    # ---------- IDEA processing ----------
    if mode in ("idea", "analytics_idea"):
        try:
            uid = safe_get_user_id(str(message.from_user.id))
            analysis = analyze_idea(text)
            db.save_idea(uid, text, analysis)
            risks = analysis.get("risks", [])
            recs = analysis.get("recommendations", [])
            reply = STRINGS.get("idea_result", "🤖 AI-анализ:\n\n{summary}\n\nПотенциал: {potential}\n\nРиски:\n- {r1}\n- {r2}\n\nРекомендации:\n1) {c1}\n2) {c2}\n3) {c3}").format(
                summary=analysis.get("summary", ""),
                potential=analysis.get("potential", ""),
                r1=risks[0] if len(risks) > 0 else "—",
                r2=risks[1] if len(risks) > 1 else "—",
                c1=recs[0] if len(recs) > 0 else "—",
                c2=recs[1] if len(recs) > 1 else "—",
                c3=recs[2] if len(recs) > 2 else "—",
            )
            await message.answer(reply, reply_markup=main_menu())
            logger.info("Idea analyzed and saved for uid=%s", uid)
        except Exception:
            logger.exception("Error analyzing idea")
            await message.answer("Ошибка при анализе идеи.", reply_markup=main_menu())
        finally:
            user_state.pop(chat, None)
        return

    # ---------- PROFIT ----------
    if mode == "profit":
        try:
            parts = [p.strip() for p in text.split(",")]
            if len(parts) < 2:
                raise ValueError("Недостаточно данных")
            revenue = float(parts[0])
            cost = float(parts[1])
            profit = revenue - cost
            margin = (profit / revenue * 100) if revenue != 0 else 0.0
            interp = "нормальная маржа" if margin >= 20 else ("низкая маржа" if margin < 10 else "средняя маржа")
            await message.answer(STRINGS.get("profit_result",
                "Прибыль = Выручка − Себестоимость\nРезультат: {profit:.2f} руб.\nМаржа: {margin:.2f}% — {interp}").format(
                profit=profit, margin=margin, interp=interp
            ), reply_markup=main_menu())
        except Exception:
            await message.answer("Неверный формат. Введи: выручка, себестоимость\nПример: 120000, 80000", reply_markup=main_menu())
        finally:
            user_state.pop(chat, None)
        return

    # ---------- ELASTIC ----------
    if mode == "elastic":
        try:
            parts = [p.strip() for p in text.split(",")]
            if len(parts) < 4:
                raise ValueError("Недостаточно данных")
            Q0, P0, Q1, P1 = map(float, parts[:4])
            if Q0 == 0 or P0 == 0:
                raise ValueError("Q0 и P0 должны быть ненулевыми")
            E = ((Q1 - Q0) / Q0) / ((P1 - P0) / P0)
            interp = "эластичный" if abs(E) > 1 else "неэластичный"
            await message.answer(STRINGS.get("elastic_result", "E = {E:.3f} — {interp}").format(E=E, interp=interp), reply_markup=main_menu())
        except Exception:
            await message.answer("Неверный формат. Введи: Q0, P0, Q1, P1\nПример: 100, 10, 90, 11", reply_markup=main_menu())
        finally:
            user_state.pop(chat, None)
        return

    # Unknown mode fallback
    await message.answer(STRINGS.get("fallback", "Не понял — используй меню."), reply_markup=main_menu())
    user_state.pop(chat, None)

# ----------------------------
# Entrypoint
# ----------------------------
async def main():
    if not TOKEN:
        logger.error("TELEGRAM_TOKEN не задан. Выход.")
        return
    logger.info("Запуск бота...")
    try:
        await dp.start_polling(bot)
    finally:
        logger.info("Shutdown: closing bot")
        try:
            await bot.session.close()
        except Exception:
            pass

if __name__ == "__main__":
    asyncio.run(main())