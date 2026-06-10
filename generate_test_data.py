"""Генератор тестовых данных для опроса предприятий."""

import random
from datetime import datetime, timedelta

import pandas as pd

from config import CSV_COLUMNS, RESPONSE_COLUMNS
from survey.organizations import DEFAULT_ORGANIZATIONS, Organization, ensure_organizations_file
from survey.storage import ensure_csv_exists

RESPONDENT_COUNT = 200


def random_datetime(days_back: int = 30) -> str:
    """Генерирует случайную дату и время за последние N дней."""
    now = datetime.now()
    random_offset = timedelta(
        days=random.randint(0, days_back),
        hours=random.randint(8, 18),
        minutes=random.randint(0, 59),
        seconds=random.randint(0, 59),
    )
    return (now - random_offset).strftime("%Y-%m-%d %H:%M:%S")


def weighted_choice(options: list[str], weights: list[float] | None = None) -> str:
    """Возвращает случайный вариант ответа."""
    return random.choices(options, weights=weights, k=1)[0]


def generate_satisfaction_innovation(age: str, digitalization_avg: float) -> str:
    """Генерирует ответ на вопрос 15 с учётом возраста и цифровизации."""
    from config import AGE_OPTIONS, YES_NO_OPTIONS

    age_index = AGE_OPTIONS.index(age)
    age_factor = age_index / max(len(AGE_OPTIONS) - 1, 1)
    yes_weight = 1.0 + 0.6 * (digitalization_avg - 0.5) - 0.5 * age_factor
    yes_weight = max(yes_weight, 0.2)
    return weighted_choice(YES_NO_OPTIONS, [yes_weight, 1.0])


def generate_percent_answers() -> dict[str, str]:
    """Генерирует ответы 100% / 80% / 50% для блока подвопросов."""
    from config import PERCENT_OPTIONS

    percent_columns = [
        column
        for column in RESPONSE_COLUMNS
        if column.startswith(
            ("технологии_", "эффект_", "фактор_", "барьер_", "трудность_", "мера_")
        )
    ]
    return {column: random.choice(PERCENT_OPTIONS) for column in percent_columns}


def generate_motivator_answers() -> dict[str, str]:
    """Генерирует ответы по шкале согласия для вопроса 17."""
    from config import AGREEMENT_OPTIONS

    motivator_columns = [
        column for column in RESPONSE_COLUMNS if column.startswith("мотиватор_")
    ]
    return {column: random.choice(AGREEMENT_OPTIONS) for column in motivator_columns}


def generate_change_answers() -> dict[str, str]:
    """Генерирует ответы Да/Нет для вопроса 16."""
    from config import YES_NO_OPTIONS

    change_columns = [
        column for column in RESPONSE_COLUMNS if column.startswith("изменение_")
    ]
    return {column: random.choice(YES_NO_OPTIONS) for column in change_columns}


def generate_respondent() -> dict:
    """Генерирует одного случайного респондента."""
    from config import (
        AGE_OPTIONS,
        DESIRED_SALARY_OPTIONS,
        EDUCATION_OPTIONS,
        EXPERIENCE_OPTIONS,
        GENDER_OPTIONS,
        LEVEL_HIGH_OPTIONS,
        LEVEL_SHARE_OPTIONS,
        POSITION_OPTIONS,
        ROLE_OPTIONS,
        SALARY_OPTIONS,
        YES_NO_OPTIONS,
    )

    age = random.choice(AGE_OPTIONS)
    percent_answers = generate_percent_answers()
    digitalization_values = [
        ["100%", "80%", "50%"].index(percent_answers["фактор_цифровизация"]) + 1,
        ["100%", "80%", "50%"].index(percent_answers["технологии_erp"]) + 1,
        ["100%", "80%", "50%"].index(percent_answers["технологии_crm"]) + 1,
    ]
    digitalization_avg = sum(digitalization_values) / (len(digitalization_values) * 3)

    return {
        "дата_время": random_datetime(),
        "пол": random.choice(GENDER_OPTIONS),
        "возраст": age,
        "стаж": random.choice(EXPERIENCE_OPTIONS),
        "должность": random.choice(POSITION_OPTIONS),
        "зарплата": random.choice(SALARY_OPTIONS),
        "уровень_образования": random.choice(EDUCATION_OPTIONS),
        **percent_answers,
        "уровень_инновационного_развития": random.choice(LEVEL_HIGH_OPTIONS),
        "доля_инновационной_продукции": random.choice(LEVEL_SHARE_OPTIONS),
        "внедрение_технологий_регулярно": random.choice(YES_NO_OPTIONS),
        "навыки_цифровых_технологий_необходимы": random.choice(YES_NO_OPTIONS),
        "подготовка_сотрудников_цифровизация": random.choice(LEVEL_HIGH_OPTIONS),
        "роль_цифровизации": random.choice(ROLE_OPTIONS),
        "инновации_повышают_профессионализм": random.choice(YES_NO_OPTIONS),
        "удовлетворенность_инновационной_активностью": generate_satisfaction_innovation(
            age,
            digitalization_avg,
        ),
        **generate_change_answers(),
        **generate_motivator_answers(),
        "привилегии_цифровые_навыки": random.choice(YES_NO_OPTIONS),
        "эффективность_зависит_от_цифровых_навыков": random.choice(YES_NO_OPTIONS),
        "удовлетворенность_условиями_труда": random.choice(YES_NO_OPTIONS),
        "желаемая_зарплата_инновации": random.choice(DESIRED_SALARY_OPTIONS),
    }


def generate_respondents(count: int) -> pd.DataFrame:
    """Генерирует DataFrame с заданным числом респондентов."""
    records = [generate_respondent() for _ in range(count)]
    return pd.DataFrame(records, columns=CSV_COLUMNS)


def save_respondents(df: pd.DataFrame, organization: Organization) -> None:
    """Сохраняет данные респондентов в CSV организации."""
    csv_file = ensure_csv_exists(organization)
    df.to_csv(csv_file, index=False, encoding="utf-8-sig")


def main() -> None:
    """Генерирует тестовые данные для всех демо-организаций."""
    ensure_organizations_file()
    for item in DEFAULT_ORGANIZATIONS:
        organization = Organization(**item)
        respondents = generate_respondents(RESPONDENT_COUNT)
        save_respondents(respondents, organization)
        print(f"Сгенерировано {len(respondents)} записей для «{organization.name}»")


if __name__ == "__main__":
    main()
