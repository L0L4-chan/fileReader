from abc import ABC, abstractmethod

from PySide6.QtWidgets import QWidget


class DocumentRenderer(ABC):
    def __init__(self) -> None:
        self.file_path = ""
        self.file_name = ""
        self._current_page = 0

    @abstractmethod
    def load(self, file_path: str) -> None:
        ...

    @abstractmethod
    def render(self) -> QWidget:
        ...

    @abstractmethod
    def page_count(self) -> int:
        ...

    @property
    def current_page(self) -> int:
        return self._current_page

    @current_page.setter
    def current_page(self, page: int) -> None:
        self._current_page = page

    @abstractmethod
    def go_to_page(self, page: int) -> None:
        ...

    @abstractmethod
    def zoom_in(self) -> None:
        ...

    @abstractmethod
    def zoom_out(self) -> None:
        ...

    @abstractmethod
    def fit_to_width(self, viewport_width: float) -> None:
        ...

    @abstractmethod
    def print_document(self) -> None:
        ...

    def close(self) -> None:
        pass
