from .base import BaseEmailTemplate


class NotificationTemplate(BaseEmailTemplate):
    @property
    def name(self) -> str:
        return "notification"

    @property
    def required_params(self) -> list:
        return ["subject", "message", "action_url"]

    def render_subject(self, data: dict) -> str:
        return data['subject']

    def render_body(self, data: dict) -> str:
        return f"""
        Уведомление от системы

        {data['message']}

        {"Ссылка для действия: " + data['action_url'] if data.get('action_url') else ""}

        ---
        Это автоматическое уведомление, пожалуйста, не отвечайте на это письмо.
        """