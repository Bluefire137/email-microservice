import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os

def send_email(to_email: str, subject: str, body: str) -> bool:
    """Отправка email через SMTP"""
    try:
        smtp_host = os.getenv('SMTP_HOST', 'localhost')
        smtp_port = int(os.getenv('SMTP_PORT', '1025'))
        smtp_user = os.getenv('SMTP_USER', '')
        smtp_password = os.getenv('SMTP_PASSWORD', '')

        # Для тестового сервера без аутентификации
        if smtp_host == 'localhost' and smtp_port == 1025:
            smtp_user = ''
            smtp_password = ''

        # Создание сообщения
        msg = MIMEMultipart()
        msg['From'] = os.getenv('FROM_EMAIL', 'noreply@example.com')
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        # Отправка
        with smtplib.SMTP(smtp_host, smtp_port) as server:
            try:
                server.ehlo()
                if smtp_user and smtp_password and hasattr(server, 'does_esmtp') and server.does_esmtp:
                    server.login(smtp_user, smtp_password)
            except (smtplib.SMTPNotSupportedError, AttributeError):
                pass

            server.send_message(msg)

        return True

    except Exception as e:
        print(f"Failed to send email to {to_email}: {e}")
        return False