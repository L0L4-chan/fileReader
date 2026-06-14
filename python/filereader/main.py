import os
import sys

# Ensure the package root is available when executing this file directly.
# If this script is run as: python python/filereader/main.py
# then sys.path contains python/filereader, so `import filereader.*` fails.
current_dir = os.path.dirname(os.path.abspath(__file__))
package_root = os.path.dirname(current_dir)
if package_root not in sys.path:
    sys.path.insert(0, package_root)

from PySide6.QtWidgets import QApplication
from filereader.ui.main_window import MainWindow


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName("fileReader")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
