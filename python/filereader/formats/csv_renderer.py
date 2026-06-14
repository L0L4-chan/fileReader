import csv
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QWidget

from filereader.engine.document_renderer import DocumentRenderer


class CsvRenderer(DocumentRenderer):
    """Renders CSV files as HTML tables."""

    def __init__(self) -> None:
        super().__init__()
        self.rows = []
        self._web_view = None

    def load(self, file_path: str) -> None:
        """Load CSV file."""
        try:
            self.file_path = file_path
            self.file_name = file_path.split("/")[-1].split("\\")[-1]
            
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                self.rows = list(reader)
        except UnicodeDecodeError:
            # Try with different encoding
            with open(file_path, 'r', encoding='latin-1') as f:
                reader = csv.reader(f)
                self.rows = list(reader)
        except Exception as e:
            raise RuntimeError(f"Failed to load CSV: {str(e)}")

    def render(self) -> QWidget:
        """Convert CSV to HTML table and render in QWebEngineView."""
        if not self.rows:
            raise RuntimeError("No CSV loaded. Call load() first.")

        html_content = self._csv_to_html()

        self._web_view = QWebEngineView()
        self._web_view.setHtml(html_content)

        return self._web_view

    def _csv_to_html(self) -> str:
        """Convert CSV to HTML table."""
        html_parts = [
            """<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        body {
            font-family: Calibri, Arial, sans-serif;
            font-size: 11pt;
            margin: 10px;
        }
        table {
            border-collapse: collapse;
            width: 100%;
            margin: 10px 0;
            background-color: #fff;
        }
        table, th, td {
            border: 1px solid #999;
        }
        th {
            background-color: #d9e1f2;
            font-weight: bold;
            padding: 6px;
            text-align: left;
        }
        td {
            padding: 6px;
            text-align: left;
        }
        tr:nth-child(even) {
            background-color: #f9f9f9;
        }
    </style>
</head>
<body>
<table>"""
        ]

        for i, row in enumerate(self.rows):
            html_parts.append("<tr>")
            tag = "th" if i == 0 else "td"
            for cell in row:
                html_parts.append(f"<{tag}>{cell}</{tag}>")
            html_parts.append("</tr>")

        html_parts.append("""</table>
</body>
</html>""")

        return "\n".join(html_parts)

    def page_count(self) -> int:
        """CSV documents don't have pages."""
        return 1

    def go_to_page(self, page: int) -> None:
        """Navigation not applicable for CSV."""
        pass

    def zoom_in(self) -> None:
        """Zoom in using WebView."""
        if self._web_view:
            self._web_view.setZoomFactor(self._web_view.zoomFactor() + 0.1)

    def zoom_out(self) -> None:
        """Zoom out using WebView."""
        if self._web_view:
            self._web_view.setZoomFactor(self._web_view.zoomFactor() - 0.1)

    def fit_to_width(self, viewport_width: float) -> None:
        """Fit to width."""
        if self._web_view:
            self._web_view.setZoomFactor(1.0)

    def print_document(self) -> None:
        """Print using WebView."""
        pass

    def close(self) -> None:
        """Close document."""
        self.rows = []
