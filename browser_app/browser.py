import sys
import threading
from PyQt5.QtWidgets import (QApplication, QMainWindow, QToolBar, QAction, QLineEdit, 
                             QTabWidget, QVBoxLayout, QWidget, QSplitter, QTextEdit, 
                             QLabel, QPushButton, QProgressBar, QMessageBox)
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtCore import QUrl, Qt, pyqtSignal, QObject
from bs4 import BeautifulSoup

# Import our AI Engine and History Manager
from browser_app.ai_engine import AIEngine
from browser_app.history_manager import HistoryManager

class WorkerSignals(QObject):
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

class AIWorker(threading.Thread):
    def __init__(self, task_func, *args):
        super().__init__()
        self.task_func = task_func
        self.args = args
        self.signals = WorkerSignals()

    def run(self):
        try:
            result = self.task_func(*self.args)
            self.signals.finished.emit(str(result))
        except Exception as e:
            self.signals.error.emit(str(e))

class BrowserTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout()
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.web_view = QWebEngineView()
        self.layout.addWidget(self.web_view)
        self.setLayout(self.layout)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Antigravity Smart Browser")
        self.resize(1200, 800)

        self.ai_engine = AIEngine()
        self.history_manager = HistoryManager()
        
        # Main Layout
        self.main_widget = QWidget()
        self.setCentralWidget(self.main_widget)
        self.layout = QVBoxLayout(self.main_widget)
        self.layout.setContentsMargins(0, 0, 0, 0)

        # Toolbar
        self.toolbar = QToolBar()
        self.addToolBar(self.toolbar)

        self.back_btn = QAction("Back", self)
        self.back_btn.triggered.connect(self.navigate_back)
        self.toolbar.addAction(self.back_btn)

        self.forward_btn = QAction("Forward", self)
        self.forward_btn.triggered.connect(self.navigate_forward)
        self.toolbar.addAction(self.forward_btn)

        self.reload_btn = QAction("Reload", self)
        self.reload_btn.triggered.connect(self.reload_page)
        self.toolbar.addAction(self.reload_btn)

        self.url_bar = QLineEdit()
        self.url_bar.returnPressed.connect(self.navigate_to_url)
        self.toolbar.addWidget(self.url_bar)

        # Splitter for Browser and AI Panel
        self.splitter = QSplitter(Qt.Horizontal)
        self.layout.addWidget(self.splitter)

        # Tabs
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.tabBarDoubleClicked.connect(self.tab_open_doubleclick)
        self.tabs.currentChanged.connect(self.current_tab_changed)
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_current_tab)
        self.splitter.addWidget(self.tabs)

        # AI Panel
        self.ai_panel = QWidget()
        self.ai_layout = QVBoxLayout(self.ai_panel)
        self.ai_layout.setContentsMargins(5, 5, 5, 5)
        
        self.ai_label = QLabel("<h2>AI Assistant</h2>")
        self.ai_layout.addWidget(self.ai_label)

        self.ai_output = QTextEdit()
        self.ai_output.setReadOnly(True)
        self.ai_layout.addWidget(self.ai_output)

        self.summarize_btn = QPushButton("Summarize Page")
        self.summarize_btn.clicked.connect(self.summarize_current_page)
        self.ai_layout.addWidget(self.summarize_btn)

        self.sentiment_btn = QPushButton("Analyze Sentiment")
        self.sentiment_btn.clicked.connect(self.analyze_sentiment_current_page)
        self.ai_layout.addWidget(self.sentiment_btn)

        self.suggest_btn = QPushButton("Suggest Related Searches")
        self.suggest_btn.clicked.connect(self.suggest_searches_current_page)
        self.ai_layout.addWidget(self.suggest_btn)

        self.qa_input = QLineEdit()
        self.qa_input.setPlaceholderText("Ask a question about this page...")
        self.qa_input.returnPressed.connect(self.ask_question)
        self.ai_layout.addWidget(self.qa_input)

        self.status_bar = QProgressBar()
        self.status_bar.setTextVisible(False)
        self.status_bar.setRange(0, 0) # Indeterminate
        self.status_bar.hide()
        self.ai_layout.addWidget(self.status_bar)

        self.splitter.addWidget(self.ai_panel)
        self.splitter.setSizes([900, 300])

        # Init first tab
        self.add_new_tab(QUrl("https://www.google.com"), "New Tab")

    def add_new_tab(self, qurl=None, label="Blank"):
        if qurl is None:
            qurl = QUrl("https://www.google.com")
        
        browser = BrowserTab()
        browser.web_view.setUrl(qurl)
        browser.web_view.urlChanged.connect(lambda qurl, browser=browser: self.update_url_bar(qurl, browser))
        browser.web_view.loadFinished.connect(lambda _, browser=browser: self.on_page_load_finished(browser))
        
        i = self.tabs.addTab(browser, label)
        self.tabs.setCurrentIndex(i)
        self.url_bar.setText(qurl.toString())

    def on_page_load_finished(self, browser):
        # Update tab title
        index = self.tabs.indexOf(browser)
        if index != -1:
            self.tabs.setTabText(index, browser.web_view.page().title())
        
        # Save to history (Uncategorized initially)
        url = browser.web_view.url().toString()
        title = browser.web_view.page().title()
        if url != "about:blank":
            self.history_manager.add_entry(url, title)
            
            # Trigger auto-categorization in background
            # We use a separate worker that doesn't update the UI text box, just the history
            # For this demo, we'll just print to console or update the AI panel if it's the current tab
            self.categorize_page_background(browser)

    def categorize_page_background(self, browser):
        def callback(html):
            text = self.extract_text_from_html(html)
            if not text: return
            
            # Define a worker that updates history on finish
            worker = AIWorker(self.ai_engine.categorize_text, text)
            worker.signals.finished.connect(lambda category: self.update_history_category_callback(browser, category))
            worker.start()
            # Keep a reference to avoid GC? In PyQt threads usually need to be kept, 
            # but here we might get away with it or we should store it.
            # For safety let's store it in the browser object
            browser.worker = worker
            
        browser.web_view.page().toHtml(callback)

    def update_history_category_callback(self, browser, category):
        url = browser.web_view.url().toString()
        title = browser.web_view.page().title()
        # In a real app we'd update the specific ID, here we just add a new entry or would need to update the last one.
        # For simplicity, let's just print it to the AI panel if active
        if self.tabs.currentWidget() == browser:
            self.ai_output.append(f"\n<i>Page categorized as: {category}</i>")
        
        # Update the last entry in history for this URL (simplified)
        # Real implementation would need a database ID.
        pass

    def tab_open_doubleclick(self, i):
        if i == -1:
            self.add_new_tab()

    def current_tab_changed(self, i):
        if self.tabs.count() > 0:
            qurl = self.tabs.currentWidget().web_view.url()
            self.url_bar.setText(qurl.toString())

    def close_current_tab(self, i):
        if self.tabs.count() < 2:
            return
        self.tabs.removeTab(i)

    def navigate_back(self):
        self.tabs.currentWidget().web_view.back()

    def navigate_forward(self):
        self.tabs.currentWidget().web_view.forward()

    def reload_page(self):
        self.tabs.currentWidget().web_view.reload()

    def navigate_to_url(self):
        url = self.url_bar.text()
        if not url.startswith("http"):
            url = "https://" + url
        self.tabs.currentWidget().web_view.setUrl(QUrl(url))

    def update_url_bar(self, q, browser=None):
        if browser != self.tabs.currentWidget():
            return
        self.url_bar.setText(q.toString())

    def get_page_content(self, callback):
        # Async retrieval of HTML
        page = self.tabs.currentWidget().web_view.page()
        page.toHtml(callback)

    def extract_text_from_html(self, html):
        soup = BeautifulSoup(html, 'html.parser')
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        text = soup.get_text()
        # Break into lines and remove leading/trailing space on each
        lines = (line.strip() for line in text.splitlines())
        # Break multi-headlines into a line each
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        # Drop blank lines
        text = '\n'.join(chunk for chunk in chunks if chunk)
        return text

    def handle_ai_result(self, result):
        self.status_bar.hide()
        self.ai_output.append(f"\n<b>AI:</b> {result}")
        self.ai_output.verticalScrollBar().setValue(self.ai_output.verticalScrollBar().maximum())

    def handle_ai_error(self, error):
        self.status_bar.hide()
        self.ai_output.append(f"\n<b>Error:</b> {error}")

    def start_ai_task(self, func, *args):
        self.status_bar.show()
        self.worker = AIWorker(func, *args)
        self.worker.signals.finished.connect(self.handle_ai_result)
        self.worker.signals.error.connect(self.handle_ai_error)
        self.worker.start()

    def summarize_current_page(self):
        self.ai_output.append("\n<i>Summarizing...</i>")
        def callback(html):
            text = self.extract_text_from_html(html)
            if not text:
                self.handle_ai_error("No text found on page.")
                return
            self.start_ai_task(self.ai_engine.summarize_text, text)
        self.get_page_content(callback)

    def analyze_sentiment_current_page(self):
        self.ai_output.append("\n<i>Analyzing sentiment...</i>")
        def callback(html):
            text = self.extract_text_from_html(html)
            if not text:
                self.handle_ai_error("No text found on page.")
                return
            self.start_ai_task(self.ai_engine.analyze_sentiment, text)
        self.get_page_content(callback)

    def suggest_searches_current_page(self):
        self.ai_output.append("\n<i>Generating search suggestions...</i>")
        def callback(html):
            text = self.extract_text_from_html(html)
            if not text:
                self.handle_ai_error("No text found on page.")
                return
            self.start_ai_task(self.ai_engine.suggest_searches, text)
        self.get_page_content(callback)

    def ask_question(self):
        question = self.qa_input.text()
        if not question:
            return
        self.ai_output.append(f"\n<b>You:</b> {question}")
        self.qa_input.clear()
        
        def callback(html):
            text = self.extract_text_from_html(html)
            if not text:
                self.handle_ai_error("No text found on page.")
                return
            self.start_ai_task(self.ai_engine.answer_question, question, text)
        self.get_page_content(callback)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
