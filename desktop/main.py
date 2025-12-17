"""Main entry point for desktop application."""

import sys
import os

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from PyQt6.QtWidgets import QApplication
from desktop.ui import MainWindow


def main():
    """Main function to run the application."""
    app = QApplication(sys.argv)
    app.setApplicationName("Competitor Monitor")
    app.setOrganizationName("Competitor Analysis AI")
    
    # Create and show main window
    window = MainWindow()
    window.show()
    
    # Run application
    sys.exit(app.exec())


if __name__ == '__main__':
    main()

