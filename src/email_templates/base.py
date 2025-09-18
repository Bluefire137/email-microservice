from abc import ABC, abstractmethod
import hashlib
import json


class BaseEmailTemplate(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @property
    @abstractmethod
    def required_params(self) -> list:
        pass

    @abstractmethod
    def render_subject(self, data: dict) -> str:
        pass

    @abstractmethod
    def render_body(self, data: dict) -> str:
        pass

    def validate_data(self, data: dict) -> bool:
        return all(param in data for param in self.required_params)

    def generate_hash(self, email: str, data: dict) -> str:
        """Генерация хеша для проверки дубликатов"""
        content = f"{email}:{json.dumps(data, sort_keys=True)}"
        return hashlib.sha256(content.encode()).hexdigest()