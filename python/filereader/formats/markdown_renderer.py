import markdown
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QWidget

from filereader.engine.document_renderer import DocumentRenderer


class MarkdownRenderer(DocumentRenderer):
    """Renders Markdown files as HTML."""

    def __init__(self) -> None:
        super().__init__()
        self.content = ""
        self._web_view = None

    def load(self, file_path: str) -> None:
        """Load Markdown file."""
        try:
            self.file_path = file_path
            self.file_name = file_path.split("/")[-1].split("\\")[-1]
            
            with open(file_path, 'r', encoding='utf-8') as f:
                self.content = f.read()
        except Exception as e:
            raise RuntimeError(f"Failed to load Markdown: {str(e)}")

    def render(self) -> QWidget:
        """Convert Markdown to HTML and render in QWebEngineView."""
        if not self.content:
            raise RuntimeError("No Markdown loaded. Call load() first.")

        html_content = self._markdown_to_html()

        self._web_view = QWebEngineView()
        self._web_view.setHtml(html_content)

        return self._web_view

    def _markdown_to_html(self) -> str:
        """Convert Markdown to HTML."""
        # Convert markdown to HTML
        html_body = markdown.markdown(self.content, extensions=['tables', 'fenced_code'])

        html_parts = [
            """<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            font-size: 14px;
            line-height: 1.6;
            color: #333;
            margin: 20px;
            max-width: 900px;
        }
        h1, h2, h3, h4, h5, h6 {
            margin-top: 24px;
            margin-bottom: 16px;
            font-weight: 600;
            line-height: 1.25;
        }
        h1 { font-size: 32px; border-bottom: 1px solid #eaecef; padding-bottom: 0.3em; }
        h2 { font-size: 24px; border-bottom: 1px solid #eaecef; padding-bottom: 0.3em; }
        h3 { font-size: 20px; }
        h4 { font-size: 16px; }
        h5 { font-size: 14px; }
        h6 { font-size: 12px; color: #6a737d; }
        
        p { margin: 0 0 16px 0; }
        
        code {
            background-color: rgba(27,31,35,.05);
            border-radius: 3px;
            font-family: 'Courier New', monospace;
            font-size: 12px;
            padding: 0.2em 0.4em;
        }
        
        pre {
            background-color: #f6f8fa;
            border: 1px solid #ddd;
            border-radius: 6px;
            padding: 16px;
            overflow: auto;
            font-family: 'Courier New', monospace;
            font-size: 12px;
        }
        
        pre code {
            background-color: transparent;
            border: none;
            padding: 0;
        }
        
        blockquote {
            border-left: 4px solid #dfe2e5;
            color: #6a737d;
            padding: 0 1em;
            margin: 0 0 16px 0;
        }
        
        table {
            border-collapse: collapse;
            width: 100%;
            margin: 16px 0;
        }
        
        table, th, td {
            border: 1px solid #dfe2e5;
        }
        
        th {
            background-color: #f6f8fa;
            font-weight: 600;
            padding: 6px 13px;
        }
        
        td {
            padding: 6px 13px;
        }
        
        ul, ol {
            margin: 0 0 16px 0;
            padding-left: 2em;
        }
        
        li {
            margin: 4px 0;
        }
        
        a {
            color: #0366d6;
            text-decoration: none;
        }
        
        a:hover {
            text-decoration: underline;
        }
        
        hr {
            background-color: #e1e4e8;
            border: 0;
            height: 2px;
            margin: 24px 0;
        }
    </style>
</head>
<body>"""
        ]

        html_parts.append(html_body)
        html_parts.append("""
</body>
</html>""")

        return "\n".join(html_parts)

    def page_count(self) -> int:
        """Markdown documents don't have pages."""
        return 1

    def go_to_page(self, page: int) -> None:
        """Navigation not applicable for Markdown."""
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
        self.content = ""
