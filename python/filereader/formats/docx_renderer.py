from docx import Document
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QWidget

from filereader.engine.document_renderer import DocumentRenderer


class DocxRenderer(DocumentRenderer):
    """Renders DOCX documents by converting to HTML."""

    def __init__(self) -> None:
        super().__init__()
        self.doc = None
        self._web_view = None

    def load(self, file_path: str) -> None:
        """Load DOCX document."""
        try:
            self.file_path = file_path
            self.file_name = file_path.split("/")[-1].split("\\")[-1]
            self.doc = Document(file_path)
        except Exception as e:
            raise RuntimeError(f"Failed to load DOCX: {str(e)}")

    def render(self) -> QWidget:
        """Convert DOCX to HTML and render in QWebEngineView."""
        if self.doc is None:
            raise RuntimeError("No DOCX loaded. Call load() first.")

        html_content = self._docx_to_html()

        self._web_view = QWebEngineView()
        self._web_view.setHtml(html_content)

        return self._web_view

    def _docx_to_html(self) -> str:
        """Convert DOCX document to HTML."""
        html_parts = [
            """<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        body {
            font-family: Calibri, Arial, sans-serif;
            font-size: 12pt;
            margin: 20px;
            line-height: 1.5;
        }
        h1 { font-size: 28pt; font-weight: bold; margin: 12pt 0; }
        h2 { font-size: 26pt; font-weight: bold; margin: 10pt 0; }
        h3 { font-size: 24pt; font-weight: bold; margin: 8pt 0; }
        p { margin: 6pt 0; }
        table { border-collapse: collapse; width: 100%; margin: 12pt 0; }
        table, td, th { border: 1px solid #999; padding: 6pt; }
        th { background-color: #f0f0f0; font-weight: bold; }
        ul, ol { margin: 6pt 0; padding-left: 30pt; }
        li { margin: 3pt 0; }
        strong { font-weight: bold; }
        em { font-style: italic; }
        u { text-decoration: underline; }
    </style>
</head>
<body>"""
        ]

        # Process paragraphs and tables
        for element in self.doc.element.body:
            if element.tag.endswith("p"):
                # It's a paragraph
                para = next(p for p in self.doc.paragraphs if p._element == element)
                html_parts.append(self._paragraph_to_html(para))
            elif element.tag.endswith("tbl"):
                # It's a table
                from docx.oxml import parse_xml
                from docx.table import Table
                tbl = Table(element, self.doc)
                html_parts.append(self._table_to_html(tbl))

        html_parts.append("""
</body>
</html>""")
        return "\n".join(html_parts)

    def _paragraph_to_html(self, para) -> str:
        """Convert a paragraph to HTML."""
        if not para.text.strip():
            return "<p></p>"

        text_html = ""
        for run in para.runs:
            text = run.text.replace("<", "&lt;").replace(">", "&gt;")
            if run.bold:
                text = f"<strong>{text}</strong>"
            if run.italic:
                text = f"<em>{text}</em>"
            if run.underline:
                text = f"<u>{text}</u>"
            text_html += text

        # Determine paragraph style
        style = para.style.name if para.style else "Normal"
        if "Heading 1" in style:
            return f"<h1>{text_html}</h1>"
        elif "Heading 2" in style:
            return f"<h2>{text_html}</h2>"
        elif "Heading 3" in style:
            return f"<h3>{text_html}</h3>"
        else:
            return f"<p>{text_html}</p>"

    def _table_to_html(self, table) -> str:
        """Convert a table to HTML."""
        html = "<table>"
        for row in table.rows:
            html += "<tr>"
            for cell in row.cells:
                html += f"<td>{cell.text}</td>"
            html += "</tr>"
        html += "</table>"
        return html

    def page_count(self) -> int:
        """DOCX documents don't have pages."""
        return 1

    def go_to_page(self, page: int) -> None:
        """Navigation not applicable for DOCX."""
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
        self.doc = None
