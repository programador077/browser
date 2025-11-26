import sys
from PyQt5.QtWidgets import QApplication
from browser_app.browser import MainWindow

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Antigravity Browser")
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
