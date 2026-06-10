"""Точка входа: веб-приложение опроса предприятий обрабатывающей промышленности."""

import streamlit as st

from survey.form import render_survey_form
from survey.organizations import render_organization_selector
from survey.storage import count_responses, render_clear_responses_panel, save_response


def configure_page() -> None:
    """Настраивает заголовок и параметры страницы Streamlit."""
    st.set_page_config(
        page_title="Опрос предприятий",
        page_icon="📋",
        layout="wide",
    )


def render_header() -> None:
    """Отображает заголовок и краткое описание опроса."""
    st.title("Опрос предприятий обрабатывающей промышленности")
    st.markdown(
        "Заполните полную анкету на этой странице. Она содержит **21 вопрос** "
        "и **5 демографических полей**. Прокрутите вниз и нажмите **Отправить**."
    )


def render_footer(organization) -> None:
    """Показывает служебную информацию о сохранении данных."""
    from survey.organizations import get_csv_path

    st.divider()
    st.caption(f"Организация: **{organization.name}**")
    st.caption(f"Файл с ответами: `{get_csv_path(organization)}`")
    st.caption(f"Сохранённых ответов: {count_responses(organization)}")
    render_clear_responses_panel(organization)


def main() -> None:
    """Запускает приложение."""
    configure_page()
    render_header()

    organization = render_organization_selector()
    st.info(f"Анкета для организации: **{organization.name}**")

    response = render_survey_form()

    if response is not None:
        try:
            save_response(response, organization)
            st.success(f"Спасибо! Ответы сохранены для организации «{organization.name}».")
        except Exception as error:
            st.error(f"Ошибка сохранения: {error}")

    render_footer(organization)


if __name__ == "__main__":
    main()
