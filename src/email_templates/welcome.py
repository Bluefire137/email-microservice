from .base import BaseEmailTemplate


class WelcomeTemplate(BaseEmailTemplate):
    @property
    def name(self) -> str:
        return "welcome"

    @property
    def required_params(self) -> list:
        return ["user_name", "company_name"]

    def render_subject(self, data: dict) -> str:
        return f"Добро пожаловать в {data['company_name']}, {data['user_name']}!"

    def render_body(self, data: dict) -> str:
        return f"""
        Здравствуйте, {data['user_name']}!

        Добро пожаловать в {data['company_name']}! Мы рады приветствовать вас в нашем сервисе.

        С уважением,
        Команда {data['company_name']}
        """