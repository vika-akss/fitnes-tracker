import pytest
from main import save_workout, get_user_workouts, EXERCISES

# ФУНКЦИЯ 1: save_workout
# Тест 1: функция вызывается без ошибок
def test_save_workout_called():
    save_workout(1, "Тест", 1, 1, 1)
    assert True  # Если дошли сюда - функция не упала

# Тест 2: функция что-то возвращает
def test_save_workout_returns():
    result = save_workout(2, "Тест", 2, 2, 2)
    # Проверяем что вернул bool
    assert result == True or result == False

# ФУНКЦИЯ 2: get_user_workouts
# Тест 3 (позитивный)
def test_get_user_workouts_positive():
    # Сохраняем тестовые данные
    save_workout(222, "Жим лёжа", 4, 8, 60)
    # Получаем
    workouts = get_user_workouts(222)
    assert workouts != None  # Должен вернуть список

# Тест 4 (негативный)
def test_get_user_workouts_negative():
    workouts = get_user_workouts(999999999)
    # Должен быть пустой список для несуществующего пользователя
    assert workouts == [] or workouts == None

# ФУНКЦИЯ 3: EXERCISES (список)
# Тест 5 (позитивный)
def test_exercises_positive():
    assert "Приседания" in EXERCISES
    assert len(EXERCISES) > 0

# Тест 6 (негативный)
def test_exercises_negative():
    assert "Бег" not in EXERCISES
    assert "Плавание" not in EXERCISES

# # Запускаем тесты
# test_save_workout_positive()
# test_save_workout_negative()
# test_get_user_workouts_positive()
# test_get_user_workouts_negative()
# test_exercises_positive()
# test_exercises_negative()