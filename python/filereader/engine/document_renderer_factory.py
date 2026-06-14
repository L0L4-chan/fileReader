import os

from filereader.engine.document_renderer import DocumentRenderer
from filereader.formats.pdf_renderer import PDFRenderer
from filereader.formats.docx_renderer import DocxRenderer
from filereader.formats.xlsx_renderer import XlsxRenderer
from filereader.formats.csv_renderer import CsvRenderer
from filereader.formats.markdown_renderer import MarkdownRenderer


class DocumentRendererFactory:
    """Factory for creating appropriate DocumentRenderer instances based on file type."""
    
    _FORMAT_MAP = {
        ".pdf": PDFRenderer,
        ".docx": DocxRenderer,
        ".xlsx": XlsxRenderer,
        ".csv": CsvRenderer,
        ".md": MarkdownRenderer,
    }

    @classmethod
    def create_renderer(cls, file_path: str) -> DocumentRenderer:
        """Create and load a renderer for the given file path.
        
        Args:
            file_path: Path to the document file
            
        Returns:
            DocumentRenderer instance with the file loaded
            
        Raises:
            ValueError: If file format is not supported
            RuntimeError: If file cannot be loaded
        """
        ext = os.path.splitext(file_path)[1].lower()
        renderer_class = cls._FORMAT_MAP.get(ext)
        if renderer_class is None:
            raise ValueError(f"Unsupported format: {ext}. Supported formats: {', '.join(cls._FORMAT_MAP.keys())}")
        
        renderer = renderer_class()
        renderer.load(file_path)
        return renderer

    @classmethod
    def get_supported_formats(cls) -> list:
        """Get list of supported file extensions."""
        return list(cls._FORMAT_MAP.keys())

