from .welcome import WelcomeTemplate
from .notification import NotificationTemplate

templates = {
    "welcome": WelcomeTemplate(),
    "notification": NotificationTemplate(),
}

def get_template(name: str):
    return templates.get(name)
