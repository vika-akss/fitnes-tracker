import pytest
from main import save_workout, get_user_workouts, EXERCISES, stats_command


def test_save_workout_called():
    save_workout(1, "Тест", 1, 1, 1)
    assert True  # Если дошли сюда - функция не упала


def test_save_workout_returns():
    result = save_workout(2, "Тест", 2, 2, 2)
    assert result is True or result is False


def test_get_user_workouts_positive():
    save_workout(222, "Жим лёжа", 4, 8, 60)
    workouts = get_user_workouts(222)
    assert workouts is not None


def test_get_user_workouts_negative():
    workouts = get_user_workouts(999999999)
    # Должен быть пустой список для нового пользователя
    assert workouts == [] or workouts is None


def test_exercises_positive():
    assert "Приседания" in EXERCISES
    assert len(EXERCISES) > 0


def test_exercises_negative():
    assert "Бег" not in EXERCISES
    assert "Плавание" not in EXERCISES


def test_save_workout_float_weight():
    """Тест сохранения с дробным весом (2.5 кг)"""
    result = save_workout(400, "Жим лёжа", 5, 5, 42.5)
    assert result is True

def test_save_workout_zero_weight():
    """Тест сохранения с весом 0 (упражнения без веса)"""
    result = save_workout(500, "Подтягивания", 4, 8, 0)
    assert result is True
