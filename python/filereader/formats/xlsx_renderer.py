from openpyxl import load_workbook
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QWidget

from filereader.engine.document_renderer import DocumentRenderer


class XlsxRenderer(DocumentRenderer):
    """Renders XLSX spreadsheets by converting to HTML."""

    def __init__(self) -> None:
        super().__init__()
        self.workbook = None
        self._web_view = None
        self._current_sheet = 0

    def load(self, file_path: str) -> None:
        """Load XLSX workbook."""
        try:
            self.file_path = file_path
            self.file_name = file_path.split("/")[-1].split("\\")[-1]
            self.workbook = load_workbook(file_path, data_only=True)
        except Exception as e:
            raise RuntimeError(f"Failed to load XLSX: {str(e)}")

    def render(self) -> QWidget:
        """Convert XLSX sheet to HTML and render in QWebEngineView."""
        if self.workbook is None:
            raise RuntimeError("No XLSX loaded. Call load() first.")

        html_content = self._xlsx_to_html()

        self._web_view = QWebEngineView()
        self._web_view.setHtml(html_content)

        return self._web_view

    def _xlsx_to_html(self) -> str:
        """Convert current XLSX sheet to HTML."""
        sheet = self.workbook.sheetnames[self._current_sheet]
        ws = self.workbook[sheet]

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
        h2 { font-size: 14pt; margin: 10px 0; }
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
<body>"""
        ]

        html_parts.append(f"<h2>Sheet: {sheet}</h2>")
        html_parts.append("<table>")

        # Get all rows
        for row in ws.iter_rows(values_only=False):
            html_parts.append("<tr>")
            for cell in row:
                value = cell.value
                if value is None:
                    value = ""
                # Check if it's a header row (first row)
                is_header = cell.row == 1
                tag = "th" if is_header else "td"
                html_parts.append(f"<{tag}>{value}</{tag}>")
            html_parts.append("</tr>")

        html_parts.append("</table>")
        html_parts.append("</body>\n</html>")

        return "\n".join(html_parts)

    def page_count(self) -> int:
        """Return number of sheets."""
        if self.workbook:
            return len(self.workbook.sheetnames)
        return 0

    def go_to_page(self, page: int) -> None:
        """Switch to a different sheet."""
        if page < 0 or page >= len(self.workbook.sheetnames):
            raise ValueError(f"Sheet {page} out of range")
        self._current_sheet = page
        self._current_page = page
        if self._web_view:
            html_content = self._xlsx_to_html()
            self._web_view.setHtml(html_content)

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
        """Close workbook."""
        self.workbook = None
