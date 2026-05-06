from abc import ABC, abstractmethod
from typing import Any, Optional


class APMInterface(ABC):
    @abstractmethod
    def start_transaction(self, name: str, type_: str = "request") -> None:
        pass

    @abstractmethod
    def end_transaction(self, name: str, result: str = "success") -> None:
        pass

    @abstractmethod
    def capture_exception(self, exc: Exception) -> None:
        pass

    @abstractmethod
    def capture_message(
        self, message: str, extra: dict[str, Any] | None = None
    ) -> None:
        pass

    @abstractmethod
    def set_context(self, context: dict[str, Any], key: str = "custom") -> None:
        pass
