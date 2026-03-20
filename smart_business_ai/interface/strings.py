STRINGS = {
"about_project": (
    "🚀 Smart Business\n\n"

    "Стоп — не пролистывай.\n"
    "Перед тем как тратить время на очередной гайд или видео, задай себе вопрос:\n"
    "у тебя есть идея, которую стоит проверить — или просто надежда, что «как-нибудь получится»?\n\n"

    "Я помогу понять это честно, быстро и без воды.\n\n"

   
    "Этот проект создан командой: Дашкалет, Зося и Яськинс.\n\n"
    "Мы сделали этот бот, потому что рынок пересыпан «инспирацией» и пустыми советами.\n"
    "Наша цель — дать инструмент, который за 3–10 минут:\n"
  

    "🎯 Для кого он\n"
    "• студенты и школьники\n"
    "• начинающие предприниматели\n"
  

    "📚 Что ты получишь\n"
    "• анализ идеи (рынок, монетизация, риски)\n"
    "• чек-лист: аудитория → продукт → деньги\n"
    "• расчёты: прибыль, точка безубыточности, эластичность\n"
    "• мини-бизнес-план (1/3/12 месяцев)\n"
    "• тесты уровня ВШЭ + практика\n\n"

   

    "🧭 Как пользоваться:\n"
    "1. 📌 Теория → изучи базу\n"
    "2. 📝 Тест → проверь себя\n"
    "3. 💡 Идея → получи анализ\n"
    "4. 🤖 Аналитика → считай показатели\n"
    "5. 👤 Профиль → смотри прогресс\n"
    "6. ⚠️ Ресурсы → учись каждый день\n\n"

),
    "start": (
        "👋 Привет, {user_first_name}!\n\n"
        "🚀 Добро пожаловать в Smart Business.\n\n"
        "Мы — {creators}, и наша цель — помочь тебе создать прибыльный бизнес.\n\n"
        "Выбери, с чего хочешь начать 👇"
    ),

    "choose_block": "📚 Выбери блок теории:",

    "choose_test": "📝 Выбери тест для проверки знаний:",

    "block_done": "✅ Блок завершён! Рекомендуем пройти тест.",

    "test_intro": "🧠 Тест: {test_name}\nВсего вопросов: {n}",

    "correct": "✅ Верно! Отличная работа.",

    "wrong": "❌ Неверно.\nПравильный ответ: {correct}",

    "test_finished": "🏁 Тест завершён!\nТвой результат: {score}/{total}",

    "prompt_idea": (
        "💡 Опиши свою бизнес‑идею подробно:\n"
        "- Что продаёшь?\n"
        "- Кому?\n"
        "- Как монетизируешь?"
    ),

    "idea_result": (
        "🤖 AI‑анализ идеи:\n\n"
        "📌 Суть:\n{summary}\n\n"
        "📈 Потенциал: {potential}\n\n"
        "⚠️ Риски:\n• {risk1}\n• {risk2}\n\n"
        "💡 Рекомендации:\n• {rec1}\n• {rec2}\n• {rec3}"
    ),

    "prompt_profit": (
        "💰 Введи данные для расчёта прибыли:\n"
        "Выручка, Себестоимость\nПример: 120000, 80000"
    ),

    "profit_result": (
        "📊 Прибыль: {profit:.2f} руб.\n"
        "📈 Маржа: {margin:.2f}% — {interp}"
    ),

    "prompt_elastic": (
        "📉 Эластичность спроса\n"
        "Введи:\nQ0, P0, Q1, P1\nПример: 100, 10, 90, 11"
    ),

    "elastic_result": "📊 E = {E:.3f} — {interp}",

    "profile": (
        "👤 Профиль:\n"
        "Имя: {name}\n"
        "📚 Блоков: {blocks}\n"
        "📝 Тестов: {tests}\n"
        "🏆 Лучший: {best}\n"
        "💡 Идей: {ideas}"
    ),

    "fallback": "🤔 Я не понял — используй меню 👇",

    "resources": (
        "⚠️ Полезные ресурсы для предпринимателя:\n\n"

        "📺 **YouTube: Каналы и видео**\n"
        "• Business с нуля: https://www.youtube.com/@biz0 — обучение бизнес‑идеям и кейсам :contentReference[oaicite:2]{index=2}\n"
        "• ПланФакт — бизнес и финансы: https://www.youtube.com/@planfactio :contentReference[oaicite:3]{index=3}\n"
        "• Александр Соколовский: https://www.youtube.com/@AlexanderSokolovskiy :contentReference[oaicite:4]{index=4}\n"
        "• Бизнес Молодость: https://www.youtube.com/c/bizmolru :contentReference[oaicite:5]{index=5}\n"
        "• Big Money: https://www.youtube.com/user/BigMoneyTV :contentReference[oaicite:6]{index=6}\n"
        "• Startup School (Y Combinator): https://www.youtube.com/playlist?list=PLQ-uHSnFig5OMuEYI4rnNz08BI4hqvHG — лекции стартапов :contentReference[oaicite:7]{index=7}\n"
        "• How to Start a Startup (лекции Стэнфорда): https://www.youtube.com/channel/UCxIJaCMEptJjxmmQgGFsnCg/feed :contentReference[oaicite:8]{index=8}\n"
        "• Harvard Business Review: https://www.youtube.com/user/harvardbusiness :contentReference[oaicite:9]{index=9}\n"
        "• Startup Grind: https://www.youtube.com/user/startupgrind :contentReference[oaicite:10]{index=10}\n"
        "• Ahrefs: https://www.youtube.com/user/AhrefsCom — маркетинг и SEO :contentReference[oaicite:11]{index=11}\n"

        "\n📚 **Курсы и лекции**\n"
        "• freeCodeCamp.org (бизнес/программ.) https://www.youtube.com/c/FreecodecampOrg\n"
        "• Coursera — Entrepreneurship: https://www.coursera.org/browse/business/entrepreneurship :contentReference[oaicite:12]{index=12}\n"
        "• Stanford eCorner: https://ecorner.stanford.edu/videos/ — интервью лидеров :contentReference[oaicite:13]{index=13}\n"
        "• MIT OpenCourseWare (экономика/бизнес): https://ocw.mit.edu/index.htm\n"
        "• TED Talks Business: https://www.youtube.com/user/TEDtalksDirector\n"

        "\n📖 **Уроки и материалы**\n"
        "• Lecture Series: How to Build a Startup https://www.youtube.com/watch?v=SmWi3hH4buc\n"
        "• Lean Startup Principles (Ries) https://www.youtube.com/watch?v=fEvKo90qBns\n"
        "• Business Model Canvas Tutorial https://www.youtube.com/watch?v=QoAOzMTLP5s\n"
        "• Marketing Fundamentals https://www.youtube.com/watch?v=BaVF5j6l7YY\n"
        "• Financial Statements Explained https://www.youtube.com/watch?v=H3Q9pVyt1pQ\n"

        "\n🌐 **Платформы и текстовые курсы**\n"
        "• Skillshare — https://www.skillshare.com\n"
        "• Udemy Entrepreneurship — https://www.udemy.com/topic/entrepreneurship\n"
        "• edX Business Courses — https://www.edx.org/learn/business\n"

        "\n💡 Совет:\n"
        "Смотри видео, читай кейсы и сразу применяй знания в практике."
    )
}