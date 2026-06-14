import os

from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import (
    QFileDialog,
    QLabel,
    QMainWindow,
    QMenu,
    QPushButton,
    QStackedWidget,
    QStatusBar,
    QToolBar,
    QVBoxLayout,
    QWidget,
    QMessageBox,
)

from filereader.engine.document_renderer_factory import DocumentRendererFactory


class MainWindow(QMainWindow):
    SUPPORTED_FILTER = "Documents (*.pdf *.docx *.xlsx *.csv *.md)"

    # ── Touch-friendly toolbar button style ──────────────────────────────────
    _TOUCH_BUTTON_STYLE = """
        QPushButton {
            min-width: 40px;
            min-height: 36px;
            padding: 4px 12px;
            font-size: 13px;
        }
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("fileReader")
        self.resize(1280, 800)

        self.file_path = ""
        self.current_renderer = None
        self.zoom_level = 100

        self._setup_ui()
        self._setup_menu()
        self._setup_toolbar()
        self._setup_navigation_shortcuts()

    # ── UI setup ─────────────────────────────────────────────────────────────

    def _setup_ui(self) -> None:
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        layout = QVBoxLayout(self.central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Use QStackedWidget to switch between different document views
        self.document_stack = QStackedWidget()
        
        # Page 0: Placeholder when no document is open
        self.placeholder = QLabel("No document opened")
        self.placeholder.setAlignment(Qt.AlignCenter)
        self.placeholder.setStyleSheet(
            "QLabel { border: 1px solid #ccc; padding: 16px; background: #fafafa; }"
        )
        self.document_stack.addWidget(self.placeholder)
        
        # Page 1: Will hold the actual document renderer
        self.document_container = QWidget()
        self.document_layout = QVBoxLayout(self.document_container)
        self.document_layout.setContentsMargins(0, 0, 0, 0)
        self.document_layout.setSpacing(0)
        self.document_stack.addWidget(self.document_container)

        layout.addWidget(self.document_stack)

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self._update_status_bar()

    # ── Menu bar ─────────────────────────────────────────────────────────────

    def _setup_menu(self) -> None:
        file_menu = self.menuBar().addMenu("&File")
        
        self.open_action = QAction("&Open...", self)
        self.open_action.setShortcut("Ctrl+O")
        self.open_action.triggered.connect(self._on_open)
        file_menu.addAction(self.open_action)

        self.recent_files_menu = QMenu("Recent Files", self)
        self.recent_files_menu.setEnabled(False)
        file_menu.addMenu(self.recent_files_menu)

        file_menu.addSeparator()
        
        self.close_action = QAction("&Close", self)
        self.close_action.setShortcut("Ctrl+W")
        self.close_action.triggered.connect(self._on_close_document)
        self.close_action.setEnabled(False)
        file_menu.addAction(self.close_action)
        
        file_menu.addSeparator()
        
        self.exit_action = QAction("E&xit", self)
        self.exit_action.setShortcut("Alt+F4")
        self.exit_action.triggered.connect(self.close)
        file_menu.addAction(self.exit_action)

    # ── Toolbar ──────────────────────────────────────────────────────────────

    def _setup_toolbar(self) -> None:
        toolbar = QToolBar("Main Toolbar", self)
        toolbar.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        toolbar.setIconSize(QSize(24, 24))
        self.addToolBar(toolbar)

        # -- Open --
        self.open_toolbar_action = QAction("Open", self)
        self.open_toolbar_action.triggered.connect(self._on_open)
        toolbar.addAction(self.open_toolbar_action)

        toolbar.addSeparator()

        # -- Zoom controls --
        self.zoom_in_action = QAction("Zoom In", self)
        self.zoom_in_action.setShortcut("Ctrl++")
        self.zoom_in_action.triggered.connect(self._on_zoom_in)
        self.zoom_in_action.setEnabled(False)
        toolbar.addAction(self.zoom_in_action)

        self.zoom_out_action = QAction("Zoom Out", self)
        self.zoom_out_action.setShortcut("Ctrl+-")
        self.zoom_out_action.triggered.connect(self._on_zoom_out)
        self.zoom_out_action.setEnabled(False)
        toolbar.addAction(self.zoom_out_action)

        self.fit_width_action = QAction("Fit Width", self)
        self.fit_width_action.triggered.connect(self._on_fit_width)
        self.fit_width_action.setEnabled(False)
        toolbar.addAction(self.fit_width_action)

        toolbar.addSeparator()

        # -- Page navigation (touch-friendly) --
        self.nav_prev_btn = QPushButton("◀ Prev")
        self.nav_prev_btn.setToolTip("Previous page (Page Up)")
        self.nav_prev_btn.setStyleSheet(self._TOUCH_BUTTON_STYLE)
        self.nav_prev_btn.clicked.connect(self._on_prev_page)
        self.nav_prev_btn.setEnabled(False)
        toolbar.addWidget(self.nav_prev_btn)

        self.nav_page_label = QLabel("  Page — / —  ")
        self.nav_page_label.setStyleSheet("font-weight: bold; padding: 0 6px;")
        self.nav_page_label.setMinimumWidth(100)
        self.nav_page_label.setAlignment(Qt.AlignCenter)
        toolbar.addWidget(self.nav_page_label)

        self.nav_next_btn = QPushButton("Next ▶")
        self.nav_next_btn.setToolTip("Next page (Page Down)")
        self.nav_next_btn.setStyleSheet(self._TOUCH_BUTTON_STYLE)
        self.nav_next_btn.clicked.connect(self._on_next_page)
        self.nav_next_btn.setEnabled(False)
        toolbar.addWidget(self.nav_next_btn)

        toolbar.addSeparator()

        # -- Print --
        #self.print_action = QAction("Print", self)
        #self.print_action.setShortcut("Ctrl+P")
        #self.print_action.triggered.connect(self._on_print)
        #self.print_action.setEnabled(False)
        #toolbar.addAction(self.print_action)

    # ── Keyboard shortcuts for page navigation ───────────────────────────────

    def _setup_navigation_shortcuts(self) -> None:
        # Page navigation — bound globally; handlers check if renderer exists.
        self._prev_shortcut = QAction("Previous Page", self)
        self._prev_shortcut.setShortcut(QKeySequence("PgUp"))
        self._prev_shortcut.triggered.connect(self._on_prev_page)
        self.addAction(self._prev_shortcut)

        self._next_shortcut = QAction("Next Page", self)
        self._next_shortcut.setShortcut(QKeySequence("PgDown"))
        self._next_shortcut.triggered.connect(self._on_next_page)
        self.addAction(self._next_shortcut)

        # Arrow keys as additional navigation
        self._prev_arrow = QAction("Previous Page (Arrow)", self)
        self._prev_arrow.setShortcut(QKeySequence("Left"))
        self._prev_arrow.triggered.connect(self._on_prev_page)
        self.addAction(self._prev_arrow)

        self._next_arrow = QAction("Next Page (Arrow)", self)
        self._next_arrow.setShortcut(QKeySequence("Right"))
        self._next_arrow.triggered.connect(self._on_next_page)
        self.addAction(self._next_arrow)

    # ── Enable / disable document actions ────────────────────────────────────

    def _set_document_actions_enabled(self, enabled: bool) -> None:
        """Enable/disable document-specific actions."""
        self.zoom_in_action.setEnabled(enabled)
        self.zoom_out_action.setEnabled(enabled)
        self.fit_width_action.setEnabled(enabled)
        #self.print_action.setEnabled(enabled)
        self.close_action.setEnabled(enabled)

    def _update_nav_controls(self) -> None:
        """Enable/disable nav buttons based on renderer state and update label."""
        if not self.current_renderer or self.current_renderer.page_count() <= 1:
            self.nav_prev_btn.setEnabled(False)
            self.nav_next_btn.setEnabled(False)
            self.nav_page_label.setText("  —  ")
            return

        total = self.current_renderer.page_count()
        current = self.current_renderer.current_page + 1  # 1-indexed for display
        self.nav_page_label.setText(f"  {current} / {total}  ")

        self.nav_prev_btn.setEnabled(current > 1)
        self.nav_next_btn.setEnabled(current < total)
        self._update_status_bar()

    # ── File open / close ────────────────────────────────────────────────────

    def _on_open(self) -> None:
        """Handle File > Open action."""
        file_name, _ = QFileDialog.getOpenFileName(
            self,
            "Open document",
            os.path.expanduser("~"),
            self.SUPPORTED_FILTER,
        )
        if not file_name:
            return

        try:
            # Close previous renderer if open
            if self.current_renderer:
                self.current_renderer.close()

            # Create new renderer for the document
            self.current_renderer = DocumentRendererFactory.create_renderer(file_name)
            self.file_path = file_name

            # Clear old widgets from container
            while self.document_layout.count():
                child = self.document_layout.takeAt(0)
                if child.widget():
                    child.widget().deleteLater()

            # Render document and add to container
            renderer_widget = self.current_renderer.render()
            self.document_layout.addWidget(renderer_widget)

            # Switch to document view
            self.document_stack.setCurrentIndex(1)
            self._set_document_actions_enabled(True)
            self._update_nav_controls()
            self._update_status_bar()

        except (ValueError, RuntimeError) as e:
            self._show_error(f"Failed to open document: {str(e)}")

    def _on_close_document(self) -> None:
        """Handle File > Close action."""
        if self.current_renderer:
            self.current_renderer.close()
            self.current_renderer = None

        # Clear document container
        while self.document_layout.count():
            child = self.document_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        self.file_path = ""
        self.document_stack.setCurrentIndex(0)
        self._set_document_actions_enabled(False)
        self._update_nav_controls()
        self._update_status_bar()

    def _on_zoom_in(self) -> None:
        """Handle zoom in action."""
        if not self.current_renderer:
            self._show_error("No document loaded.")
            return
        try:
            self.current_renderer.zoom_in()
            self._update_status_bar()
        except Exception as e:
            self._show_error(f"Zoom failed: {str(e)}")

    def _on_zoom_out(self) -> None:
        """Handle zoom out action."""
        if not self.current_renderer:
            self._show_error("No document loaded.")
            return
        try:
            self.current_renderer.zoom_out()
            self._update_status_bar()
        except Exception as e:
            self._show_error(f"Zoom failed: {str(e)}")

    def _on_fit_width(self) -> None:
        """Handle fit to width action."""
        if not self.current_renderer:
            self._show_error("No document loaded.")
            return
        try:
            self.current_renderer.fit_to_width(self.width())
            self._update_status_bar()
        except Exception as e:
            self._show_error(f"Fit to width failed: {str(e)}")

    # ── Page navigation ──────────────────────────────────────────────────

    def _on_prev_page(self) -> None:
        """Navigate to the previous page."""
        if not self.current_renderer:
            return
        try:
            current = self.current_renderer.current_page
            if current > 0:
                self.current_renderer.go_to_page(current - 1)
                self._update_nav_controls()
        except Exception as e:
            self._show_error(f"Navigation failed: {str(e)}")

    def _on_next_page(self) -> None:
        """Navigate to the next page."""
        if not self.current_renderer:
            return
        try:
            current = self.current_renderer.current_page
            total = self.current_renderer.page_count()
            if current < total - 1:
                self.current_renderer.go_to_page(current + 1)
                self._update_nav_controls()
        except Exception as e:
            self._show_error(f"Navigation failed: {str(e)}")

    # ── Print ────────────────────────────────────────────────────────────

    def _on_print(self) -> None:
        """Handle print action."""
        if not self.current_renderer:
            self._show_error("No document loaded.")
            return
        try:
            self.current_renderer.print_document()
            QMessageBox.information(self, "Print", "Printing functionality is not yet implemented.")
        except Exception as e:
            self._show_error(f"Print failed: {str(e)}")

    def _update_status_bar(self) -> None:
        """Update status bar with document info."""
        if self.file_path and self.current_renderer:
            page_info = ""
            if self.current_renderer.page_count() > 1:
                page_info = f" | Page {self.current_renderer.current_page + 1}/{self.current_renderer.page_count()}"
            
            self.status_bar.showMessage(
                f"File: {os.path.basename(self.file_path)}{page_info}"
            )
        else:
            self.status_bar.showMessage("Ready")

    def _show_error(self, message: str) -> None:
        """Show error message dialog."""
        QMessageBox.warning(self, "fileReader", message)
