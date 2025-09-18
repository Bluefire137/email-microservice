import hashlib
import json

def generate_message_hash(email: str, template_name: str, data: dict) -> str:
    """Генерация хеша для проверки дубликатов"""
    content = f"{email}:{template_name}:{json.dumps(data, sort_keys=True)}"
    return hashlib.sha256(content.encode()).hexdigest()