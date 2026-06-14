import fitz  # PyMuPDF
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QPixmap, QImage
from PySide6.QtWidgets import (
    QLabel,
    QScrollArea,
    QVBoxLayout,
    QWidget,
    QMessageBox,
)
from PySide6.QtPrintSupport import QPrinter, QPrintDialog

from filereader.engine.document_renderer import DocumentRenderer


class PDFRenderer(DocumentRenderer):
    """Renders PDF documents using PyMuPDF (fitz)."""

    def __init__(self) -> None:
        super().__init__()
        self.pdf_document = None
        self._page_count = 0
        self._zoom_level = 1.0
        self._current_page_widget = None
        self._scroll_area = None
        self._parent_window = None

    def load(self, file_path: str) -> None:
        """Load and parse the PDF document."""
        try:
            self.file_path = file_path
            self.file_name = file_path.split("/")[-1].split("\\")[-1]
            self.pdf_document = fitz.open(file_path)
            self._page_count = self.pdf_document.page_count
            self._current_page = 0
            self._zoom_level = 1.0
        except Exception as e:
            raise RuntimeError(f"Failed to load PDF: {str(e)}")

    def render(self) -> QWidget:
        """Return the Qt widget to display the PDF."""
        if self.pdf_document is None:
            raise RuntimeError("No PDF loaded. Call load() first.")

        self._scroll_area = QScrollArea()
        self._scroll_area.setWidgetResizable(True)
        self._scroll_area.setStyleSheet("QScrollArea { background-color: #333; }")

        self._current_page_widget = QLabel()
        self._current_page_widget.setAlignment(Qt.AlignCenter)
        self._current_page_widget.setStyleSheet("QLabel { background-color: #333; }")

        self._scroll_area.setWidget(self._current_page_widget)
        self._render_current_page()

        return self._scroll_area

    def _render_current_page(self) -> None:
        """Render the current page as an image."""
        if self.pdf_document is None or self._current_page_widget is None:
            return

        page = self.pdf_document[self._current_page]
        
        # Render page to image with zoom
        mat = fitz.Matrix(self._zoom_level, self._zoom_level)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        
        # Convert PyMuPDF pixmap to QImage
        img_data = pix.tobytes("ppm")
        q_img = QImage()
        q_img.loadFromData(img_data, "PPM")
        
        pixmap = QPixmap.fromImage(q_img)
        self._current_page_widget.setPixmap(pixmap)

    def page_count(self) -> int:
        """Get total page count."""
        return self._page_count

    def go_to_page(self, page: int) -> None:
        """Navigate to a specific page (0-indexed)."""
        if page < 0 or page >= self._page_count:
            raise ValueError(f"Page {page} out of range (0-{self._page_count - 1})")
        self.current_page = page  # Use the property setter for consistency
        self._render_current_page()

    def zoom_in(self) -> None:
        """Increase zoom level by 20%."""
        self._zoom_level = min(self._zoom_level + 0.2, 3.0)
        self._render_current_page()

    def zoom_out(self) -> None:
        """Decrease zoom level by 20%."""
        self._zoom_level = max(self._zoom_level - 0.2, 0.5)
        self._render_current_page()

    def fit_to_width(self, viewport_width: float) -> None:
        """Fit page to viewport width."""
        if self.pdf_document is None:
            return
        page = self.pdf_document[self._current_page]
        page_width = page.rect.width
        self._zoom_level = viewport_width / page_width
        self._render_current_page()

    def print_document(self) -> None:
        """Print the PDF document."""
        if self.pdf_document is None:
            return
        try:
            printer = QPrinter(QPrinter.HighResolution)
            # You could customize printer settings here
            # For now, just show that printing is supported
            raise NotImplementedError("PDF printing requires additional setup")
        except NotImplementedError:
            pass

    def close(self) -> None:
        """Close the PDF document."""
        if self.pdf_document:
            self.pdf_document.close()
            self.pdf_document = None

    def __del__(self):
        """Cleanup on deletion."""
        self.close()
