"""Создаёт случайную организацию и генерирует для неё ответы респондентов."""

import random
import re
import string

from generate_test_data import generate_respondents, save_respondents
from survey.organizations import add_organization, get_organization_by_slug, load_organizations

RESPONDENT_COUNT = 400

COMPANY_PREFIXES = ["ТОО", "АО", "ТОО"]
COMPANY_CORES = [
    "Алмаш",
    "СтальПром",
    "ТехноКаз",
    "Индустрия",
    "МеталлСервис",
    "ПромАвто",
    "КазМеханика",
    "СеверМаш",
    "ТитанПром",
    "ЭнергоДеталь",
]
COMPANY_SUFFIXES = ["Плюс", "Индастри", "Завод", "Пром", "Групп", "Холдинг"]


def _random_slug(core: str) -> str:
    """Формирует уникальный slug латиницей."""
    translit_map = {
        "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "e",
        "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m",
        "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
        "ф": "f", "х": "h", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "sch",
        "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
    }
    slug = "".join(translit_map.get(char, char) for char in core.lower())
    slug = re.sub(r"[^a-z0-9]+", "-", slug).strip("-")
    suffix = "".join(random.choices(string.ascii_lowercase + string.digits, k=4))
    return f"{slug}-{suffix}"


def generate_random_company_name() -> tuple[str, str]:
    """Возвращает случайное название компании и уникальный slug."""
    prefix = random.choice(COMPANY_PREFIXES)
    core = random.choice(COMPANY_CORES) + random.choice(COMPANY_SUFFIXES)
    name = f"{prefix} {core}"

    existing_slugs = {org.slug for org in load_organizations()}
    slug = _random_slug(core)
    while slug in existing_slugs:
        slug = _random_slug(core)

    return name, slug


def main() -> None:
    """Создаёт организацию и 400 случайных ответов анкеты."""
    name, slug = generate_random_company_name()

    if get_organization_by_slug(slug):
        organization = get_organization_by_slug(slug)
    else:
        organization = add_organization(name=name, slug=slug)

    respondents = generate_respondents(RESPONDENT_COUNT)
    save_respondents(respondents, organization)

    print(f"Организация: {organization.name}")
    print(f"Slug: {organization.slug}")
    print(f"Сгенерировано респондентов: {len(respondents)}")
    print(f"Файл: data/responses/{organization.slug}.csv")


if __name__ == "__main__":
    main()
