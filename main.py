# Основные библиотеки Python
import csv
import os
import logging
import asyncio
from datetime import datetime
# базовая структура телеграм бота на aiogram создана на основе официальных примеров и шаблонов: https://docs.aiogram.dev/en/latest/
from aiogram import Bot, Dispatcher,types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.enums import ParseMode

API_TOKEN = "8304008212:AAHq4dcmIYZvVjp21z2vW3_99DDC5eEOsHI"

DATA_FILE = "workouts.csv"

# Список упражнений
EXERCISES = ["Приседания", "Жим лёжа", "Становая тяга", "Подтягивания", "Отжимания"]

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ========== СОСТОЯНИЯ (FSM) ==========
class AddWorkout(StatesGroup):
    """
    Машина состояний для добавления тренировки.

    :ivar exercise: Состояние выбора упражнения.
    :type exercise: State
    :ivar sets: Состояние ввода количества подходов.
    :type sets: State
    :ivar reps: Состояние ввода количества повторений.
    :type reps: State
    :ivar weight: Состояние ввода веса.
    :type weight: State
    """
    exercise = State()
    sets = State()
    reps = State()
    weight = State()

# ========== БАЗА ДАННЫХ ==========
def init_db():
    """
    Создаёт файл для хранения тренировок, если его нет.

    :raises PermissionError: Если нет прав для создания файла.
    :raises OSOError: При других ошибках файловой системы.
    """
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['user_id', 'date', 'exercise', 'sets', 'reps', 'weight'])
        logger.info("✅ Создан файл workouts.csv")

def save_workout(user_id: int, exercise: str, sets: int, reps: int, weight: float) -> bool:
    """
    Сохраняет тренировку в CSV файл.

    :param user_id: Идентификатор пользователя Telegram.
    :type user_id: int
    :param exercise: Название упражнения.
    :type exercise: str
    :param sets: Количество подходов.
    :type sets: int
    :param reps: Количество повторений.
    :type reps: int
    :param weight: Вес в килограммах.
    :type weight: float
    :returns: True если сохранение успешно, False если ошибка.
    :rtype: bool
    :raises FileNotFoundError: Если файл не существует.
    :raises PermissionError: Если нет прав для записи.
    """
    try:
        date = datetime.now().strftime("%Y-%m-%d %H:%M")
        with open(DATA_FILE, 'a', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([user_id, date, exercise, sets, reps, weight])
        return True
    except Exception as e:
        logger.error(f"❌ Ошибка сохранения: {e}")
        return False

def get_user_workouts(user_id: int, limit: int = 10) -> list:
    """
    Получает тренировки пользователя.

    :param user_id: Идентификатор пользователя.
    :type user_id: int
    :param limit: Максимальное количество записей.
    :type limit: int
    :returns: Список тренировок пользователя.
    :rtype: list
    :raises FileNotFoundError: Если файл с тренировками не существует.
    """
    workouts = []
    if not os.path.exists(DATA_FILE):
        return workouts

    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if int(row['user_id']) == user_id:
                    workouts.append(row)
    except Exception as e:
        logger.error(f"❌ Ошибка чтения: {e}")

    return workouts[-limit:] if limit else workouts


# ========== КОМАНДЫ БОТА ==========
async def start_command(message: types.Message):
    """
    Обработчик команды /start.

    :param message: Сообщение от пользователя.
    :type message: types.Message
    """
    await message.answer(
        f"Привет, {message.from_user.first_name}! 🏋️\n\n"
        "Я - фитнес-трекер.\n"
        "Используй команды:\n"
        "/add - добавить тренировку\n"
        "/history - история тренировок\n"
        "/stats - статистика\n"
        "/progress - прогресс по упражнению\n"
        "/help - помощь",
        parse_mode=ParseMode.MARKDOWN
    )


async def help_command(message: types.Message):
    """
    Обрабатывает команду /help. Отправляет справку по командам.

    :param message: Сообщение от пользователя с командой.
    :type message: types.Message
    """
    await message.answer(
        "📖 **Помощь по командам:**\n\n"
        "/add - добавить тренировку\n"
        "• Выберите упражнение\n"
        "• Введите подходы\n"
        "• Введите повторения\n"
        "• Введите вес\n\n"
        "/history - последние 10 тренировок\n"
        "/stats - общая статистика\n\n"
        "Начни с команды /add !",
        parse_mode=ParseMode.MARKDOWN
    )


async def history_command(message: types.Message):
    """
    Обрабатывает команду /history. Показывает последние тренировки пользователя.

    :param message: Сообщение от пользователя с командой.
    :type message: types.Message
    """
    workouts = get_user_workouts(message.from_user.id, limit=10)

    if not workouts:
        await message.answer("📭 У вас пока нет тренировок.\n\nДобавьте первую: /add")
        return

    text = "📋 **Ваши последние тренировки:**\n\n"
    for i, w in enumerate(reversed(workouts), 1):
        date_short = w['date'][:10]
        text += f"{i}. {date_short} - {w['exercise']}\n"
        text += f"   {w['sets']}×{w['reps']} @ {w['weight']}кг\n\n"

    await message.answer(text, parse_mode=ParseMode.MARKDOWN)


async def stats_command(message: types.Message):
    """
    Обрабатывает команду /stats. Показывает статистику тренировок.

    :param message: Сообщение от пользователя с командой.
    :type message: types.Message
    """
    workouts = get_user_workouts(message.from_user.id, limit=100)

    if not workouts:
        await message.answer("📭 Нет данных для статистики.")
        return
    dates = set()
    exercises_set = set()
    total_volume = 0

    for w in workouts:
        # Добавляем дату тренировки
        date = w['date'][:10]  # Берем только дату (без времени)
        dates.add(date)
        # Добавляем упражнение
        exercises_set.add(w['exercise'])
        # Считаем тоннаж
        try:
            sets = int(w['sets'])
            reps = int(w['reps'])
            weight = float(w['weight'])
            total_volume += sets * reps * weight
        except:
            pass

    # Дни тренировок = количество тренировок
    total_workouts = len(dates)
    diff_exercises = len(exercises_set)

    # Если нужна самая частая дата тренировок
    if workouts:
        # Находим самую частую дату тренировок
        from collections import Counter
        date_counts = Counter([w['date'][:10] for w in workouts])
        most_common_date = date_counts.most_common(1)[0]

    await message.answer(
        f"📊 **Ваша статистика:**\n\n"
        f"Всего тренировок: {total_workouts}\n"
        f"Разных упражнений: {diff_exercises}\n"
        f"Общий тоннаж: {total_volume:.0f} кг\n"
        f"Активных дней: {total_workouts}",
        parse_mode=ParseMode.MARKDOWN
    )


async def progress_command(message: types.Message):
    """
    Показывает прогресс по конкретному упражнению

    :param message: Сообщение от пользователя.
    :type message: types.Message
    """
    try:
        workouts = get_user_workouts(message.from_user.id, limit=100)

        if not workouts:
            await message.answer("📭 Нет данных для просмотра прогресса.")
            return

        # Группируем по упражнениям
        progress = {}
        for w in workouts:
            ex = w['exercise']
            if ex not in progress:
                progress[ex] = []
            progress[ex].append(w)

        # Формируем ответ
        text = "📈 **Прогресс по упражнениям:**\n\n"

        for exercise, ex_workouts in progress.items():
            text += f"🏋️ **{exercise}**: {len(ex_workouts)} раз\n"

            # Показываем последние 3 веса
            last_workouts = ex_workouts[-3:]  # Последние 3 тренировки
            for w in last_workouts:
                date_short = w['date'][:10]
                text += f"   {date_short}: {w['weight']}кг\n"
            text += "\n"

        await message.answer(text, parse_mode=ParseMode.MARKDOWN)

    except Exception as e:
        logger.error(f"❌ Ошибка в progress_command: {e}")
        await message.answer("❌ Ошибка при получении прогресса")

async def handle_unknown_message(message: types.Message):
    """
    Обработчик случайных сообщений, не являющихся командами.

    :param message: Сообщение от пользователя.
    :type message: types.Message
    """
    await message.answer(
        "🤔 Я не понимаю это сообщение!\n\n"
        "Используйте команды:\n"
        "/start - начало работы\n"
        "/add - добавить тренировку\n"
        "/history - история\n"
        "/stats - статистика\n"
        "/progress - прогресс по упражнению\n"
        "/help - помощь"
    )

# ========== ДИАЛОГ ДОБАВЛЕНИЯ ТРЕНИРОВКИ ==========
async def add_command(message: types.Message, state: FSMContext):
    """
    Начинает процесс добавления тренировки.

    :param message: Сообщение от пользователя с командой /add.
    :type message: types.Message
    :param state: Текущее состояние FSM.
    :type state: FSMContext
    """
    # Создаём клавиатуру с упражнениями
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=ex) for ex in EXERCISES[i:i + 2]]
            for i in range(0, len(EXERCISES), 2)
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )

    await message.answer("🏋️ Выберите упражнение:", reply_markup=keyboard)
    await state.set_state(AddWorkout.exercise)


async def process_exercise(message: types.Message, state: FSMContext):
    """
    Обрабатывает выбор упражнения пользователем.

    :param message: Сообщение с выбранным упражнением.
    :type message: types.Message
    :param state: Текущее состояние FSM.
    :type state: FSMContext
    :raises ValueError: Если выбрано упражнение не из списка.
    """
    if message.text not in EXERCISES:
        await message.answer("Выберите упражнение из списка!")
        return

    await state.update_data(exercise=message.text)
    await message.answer(
        f"✅ {message.text}\n\nВведите количество подходов:",
        reply_markup=types.ReplyKeyboardRemove()
    )
    await state.set_state(AddWorkout.sets)


async def process_sets(message: types.Message, state: FSMContext):
    """
    Обрабатывает ввод количества подходов.

    :param message: Сообщение с количеством подходов.
    :type message: types.Message
    :param state: Текущее состояние FSM.
    :type state: FSMContext
    :raises ValueError: Если введено некорректное число.
    """
    try:
        sets = int(message.text)
        if sets <= 0:
            raise ValueError
    except ValueError:
        await message.answer("Введите целое положительное число!")
        return

    await state.update_data(sets=sets)
    await message.answer("Введите количество повторений в подходе:")
    await state.set_state(AddWorkout.reps)

async def process_reps(message: types.Message, state: FSMContext):
    """
    Обрабатывает ввод количества повторений.

    :param message: Сообщение с количеством повторений.
    :type message: types.Message
    :param state: Текущее состояние FSM.
    :type state: FSMContext
    :raises ValueError: Если введено некорректное число.
    """
    try:
        reps = int(message.text)
        if reps <= 0:
            raise ValueError
    except ValueError:
        await message.answer("Введите целое положительное число!")
        return

    await state.update_data(reps=reps)
    await message.answer("Введите вес (кг). Если без веса - введите 0:")
    await state.set_state(AddWorkout.weight)


async def process_weight(message: types.Message, state: FSMContext):
    """
    Обрабатывает ввод веса и сохраняет тренировку.

    :param message: Сообщение с весом.
    :type message: types.Message
    :param state: Текущее состояние FSM.
    :type state: FSMContext
    :raises ValueError: Если введён отрицательный вес или не число.
    """
    try:
        weight = float(message.text)
        if weight < 0:
            raise ValueError
    except ValueError:
        await message.answer("Введите число! Например: 42.5")
        return

    # Получаем все данные из состояния
    data = await state.get_data()

    # Сохраняем тренировку
    if save_workout(message.from_user.id, data['exercise'], data['sets'], data['reps'], weight):
        await message.answer(
            f"✅ **Тренировка сохранена!**\n\n"
            f"{data['exercise']}\n"
            f"{data['sets']} подхода × {data['reps']} повторений\n"
            f"Вес: {weight} кг\n\n"
            f"Посмотреть историю: /history",
            parse_mode=ParseMode.MARKDOWN
        )
    else:
        await message.answer("❌ Ошибка при сохранении тренировки")

    # Завершаем состояние
    await state.clear()

# ========== ЗАПУСК БОТА ==========
async def main():
    """
    Главная функция запуска бота.
    Инициализирует компоненты и запускает опрос сообщений.
    """
    bot = Bot(token=API_TOKEN)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    # Регистрация команд
    dp.message.register(start_command, Command("start"))
    dp.message.register(help_command, Command("help"))
    dp.message.register(history_command, Command("history"))
    dp.message.register(stats_command, Command("stats"))
    dp.message.register(add_command, Command("add"))
    dp.message.register(progress_command, Command("progress"))
    # Регистрация обработчиков состояний
    dp.message.register(process_exercise, AddWorkout.exercise)
    dp.message.register(process_sets, AddWorkout.sets)
    dp.message.register(process_reps, AddWorkout.reps)
    dp.message.register(process_weight, AddWorkout.weight)

    # Регистрация обработчика случайных сообщений
    dp.message.register(handle_unknown_message)

    # Инициализация базы данных
    init_db()

    # Запуск бота
    print("✅ Бот запущен")
    print("📱 Ищите бота в Telegram и напишите /start")
    print("🛑 Нажмите Ctrl+C для остановки")

    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

