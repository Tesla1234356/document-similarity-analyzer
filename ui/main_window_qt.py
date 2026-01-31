import sys
import os
import webbrowser
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QPushButton, QTabWidget, QTextEdit, QFileDialog, 
    QMessageBox, QScrollArea, QFrame, QSplitter, 
    QProgressBar, QGroupBox, QLineEdit, QDialog, QStackedWidget,
    QSizePolicy
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont, QColor

from src.model_engine import Recommender
from src.text_processing import extract_text_from_pdf
from src.gemini_client import analyze_text
from src.config import DATA_DIR
from ui.dendrogram_widget import DendrogramWidget

# --- Stylesheet ---
STYLESHEET = """
QMainWindow { background-color: #f5f6fa; }
QTabWidget::pane { border: 1px solid #dcdcdc; background-color: white; border-radius: 5px; }
QTabBar::tab { background: #e1e1e1; color: #2c3e50; padding: 10px 20px; border-top-left-radius: 5px; border-top-right-radius: 5px; margin-right: 2px; font-weight: bold; }
QTabBar::tab:selected { background: white; border-bottom: 2px solid #3498db; color: #2980b9; }
QPushButton { background-color: #3498db; color: white; border: none; padding: 8px 15px; border-radius: 4px; font-weight: bold; }
QPushButton:hover { background-color: #2980b9; }
QPushButton:disabled { background-color: #bdc3c7; }
QLineEdit, QTextEdit { border: 1px solid #dcdcdc; border-radius: 4px; padding: 5px; background-color: white; font-family: "Segoe UI", sans-serif; }
QGroupBox { font-weight: bold; border: 1px solid #dcdcdc; border-radius: 5px; margin-top: 10px; background-color: white; }
QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 3px 0 3px; color: #2c3e50; }
QLabel { color: #2c3e50; font-family: "Segoe UI", sans-serif; }
"""

class PdfWorker(QThread):
    finished_signal = pyqtSignal(str, str)
    def __init__(self, path):
        super().__init__()
        self.path = path
    def run(self):
        try:
            text = extract_text_from_pdf(self.path)
            if text: self.finished_signal.emit("success", text)
            else: self.finished_signal.emit("error", "No text extracted")
        except Exception as e: self.finished_signal.emit("error", str(e))

class TrainingWorker(QThread):
    log_signal = pyqtSignal(str)
    finished_signal = pyqtSignal()
    def __init__(self, recommender, csv_path):
        super().__init__()
        self.recommender = recommender
        self.csv_path = csv_path
    def run(self):
        try:
            self.recommender.train_model(self.csv_path, status_callback=self.log_callback)
            self.finished_signal.emit()
        except Exception as e: self.log_signal.emit(f"ERROR: {e}")
    def log_callback(self, msg): self.log_signal.emit(msg)

class AnalysisWorker(QThread):
    status_signal = pyqtSignal(str) 
    result_signal = pyqtSignal(dict, list, object) 
    error_signal = pyqtSignal(str)
    
    def __init__(self, recommender, text):
        super().__init__()
        self.recommender = recommender
        self.text = text

    def run(self):
        try:
            self.status_signal.emit("1/2: Analizando documento con Gemini (Español)...")
            title, abstract = analyze_text(self.text)
            input_data = {'title': title, 'abstract': abstract, 'source': 'Documento Cargado', 'score': 1.0}
            self.status_signal.emit("2/2: Calculando Embeddings y Similitud...")
            recs, query_vec = self.recommender.get_recommendations(abstract)
            self.status_signal.emit("¡Análisis completado!")
            self.result_signal.emit(input_data, recs, query_vec)
        except Exception as e: self.error_signal.emit(str(e))

class ResultCard(QFrame):
    def __init__(self, index, data, on_details_click, parent=None):
        super().__init__(parent)
        self.data = data
        self.on_details_click = on_details_click
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setStyleSheet("QFrame { background-color: white; border-radius: 8px; border: 1px solid #e0e0e0; } QFrame:hover { border: 1px solid #3498db; }")
        l = QVBoxLayout(self)
        t = QLabel(f"{index}. {data.get('title', 'Sin Título')}")
        t.setWordWrap(True)
        t.setStyleSheet("font-weight: bold; font-size: 14px; color: #2980b9; border: none;")
        l.addWidget(t)
        m = QHBoxLayout()
        score_pct = int(data['score'] * 100)
        color_score = "#27ae60" if score_pct > 70 else "#f39c12"
        lbl_s = QLabel(f"Similitud: {score_pct}% | {data.get('source', 'N/A')}")
        lbl_s.setStyleSheet(f"color: {color_score}; font-weight: bold; border: none; font-size: 13px;")
        m.addWidget(lbl_s)
        m.addStretch()
        l.addLayout(m)
        abs_t = data.get('abstract', '')
        lbl_sn = QLabel((abs_t[:200] + "...") if len(abs_t) > 200 else abs_t)
        lbl_sn.setWordWrap(True)
        lbl_sn.setStyleSheet("color: #34495e; margin-top: 5px; border: none;")
        l.addWidget(lbl_sn)
        b = QHBoxLayout()
        br = QPushButton("📖 Leer Completo")
        br.clicked.connect(lambda: self.on_details_click(self.data))
        b.addWidget(br)
        if data.get('link'):
            bw = QPushButton("🌐 Web")
            bw.clicked.connect(lambda: webbrowser.open(data['link']))
            b.addWidget(bw)
        b.addStretch()
        l.addLayout(b)

class MainWindowQt(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sistema de Recomendación - Tesis UNA Puno (Deep Learning)")
        self.resize(1300, 900)
        self.setStyleSheet(STYLESHEET)
        self.recommender = Recommender()
        self.is_ready = self.recommender.load_models()
        self.full_extracted_text = None
        self.current_input_data = {}
        self.current_recs_data = []
        self.current_query_vec = None 
        self.init_ui()
    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_l = QVBoxLayout(central)
        self.tabs = QTabWidget()
        main_l.addWidget(self.tabs)
        self.tab_user = QWidget()
        self.tab_admin = QWidget()
        self.tabs.addTab(self.tab_user, "Investigación & Búsqueda")
        self.tabs.addTab(self.tab_admin, "Gestión de Datos")
        self.setup_user_tab()
        self.setup_admin_tab()
        self.status_label = QLabel("Sistema listo (Deep Learning).")
        self.statusBar().addWidget(self.status_label)
    def setup_admin_tab(self):
        l = QVBoxLayout(self.tab_admin)
        l.setContentsMargins(30, 30, 30, 30)
        t = QLabel("Panel de Entrenamiento (Embeddings SBERT)")
        t.setStyleSheet("font-size: 20px; font-weight: bold;")
        l.addWidget(t)
        self.txt_csv_path = QLineEdit()
        self.txt_csv_path.setText(os.path.join(DATA_DIR, "tesis_unap_titulo_resumen.csv"))
        l.addWidget(self.txt_csv_path)
        self.btn_train = QPushButton("▶ INICIAR PROCESAMIENTO")
        self.btn_train.clicked.connect(self.start_training)
        l.addWidget(self.btn_train)
        self.txt_log = QTextEdit()
        self.txt_log.setReadOnly(True)
        l.addWidget(self.txt_log)
    def setup_user_tab(self):
        layout = QVBoxLayout(self.tab_user)
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        layout.addWidget(self.splitter)
        self.left_panel = QWidget()
        l_l = QVBoxLayout(self.left_panel)
        gb_load = QGroupBox("1. Documento Base")
        gl = QVBoxLayout(gb_load)
        self.btn_pdf = QPushButton("📄 Cargar PDF")
        self.btn_pdf.clicked.connect(self.load_pdf)
        gl.addWidget(self.btn_pdf)
        self.lbl_pdf_name = QLabel("Sin archivo")
        gl.addWidget(self.lbl_pdf_name)
        l_l.addWidget(gb_load)
        gb_an = QGroupBox("2. Análisis Gemini")
        al = QVBoxLayout(gb_an)
        self.txt_analysis = QTextEdit()
        self.txt_analysis.setReadOnly(True)
        al.addWidget(self.txt_analysis)
        l_l.addWidget(gb_an)
        self.btn_recommend = QPushButton("🔍 ANALIZAR Y BUSCAR")
        self.btn_recommend.clicked.connect(self.start_analysis)
        l_l.addWidget(self.btn_recommend)
        self.splitter.addWidget(self.left_panel)
        self.right_panel = QWidget()
        r_l = QVBoxLayout(self.right_panel)
        r_l.setContentsMargins(0,0,0,0)
        h = QHBoxLayout(); h.setContentsMargins(10,10,10,0)
        h.addWidget(QLabel("3. Resultados de Similitud"))
        h.addStretch()
        self.btn_view_graph = QPushButton("📊 Ver Mapa Jerárquico (Gozu)")
        self.btn_view_graph.clicked.connect(self.show_dendrogram)
        self.btn_view_graph.setEnabled(False)
        h.addWidget(self.btn_view_graph)
        r_l.addLayout(h)
        self.stack = QStackedWidget()
        r_l.addWidget(self.stack)
        self.page_list = QWidget()
        pl = QVBoxLayout(self.page_list)
        self.scroll = QScrollArea(); self.scroll.setWidgetResizable(True)
        self.res_cont = QWidget(); self.res_layout = QVBoxLayout(self.res_cont)
        self.res_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.scroll.setWidget(self.res_cont)
        pl.addWidget(self.scroll)
        self.stack.addWidget(self.page_list)
        self.page_graph = QWidget()
        pg = QVBoxLayout(self.page_graph)
        bb = QPushButton("⬅ Volver a Panel de Control"); bb.setFixedWidth(180)
        bb.clicked.connect(self.show_list); pg.addWidget(bb)
        self.graph_scroll = QScrollArea(); self.graph_scroll.setWidgetResizable(True)
        graph_container = QWidget(); gc_layout = QVBoxLayout(graph_container)
        self.dendrogram_widget = DendrogramWidget(on_click_callback=self.open_details_dialog)
        self.dendrogram_widget.setMinimumSize(1000, 800)
        gc_layout.addWidget(self.dendrogram_widget)
        self.graph_scroll.setWidget(graph_container)
        pg.addWidget(self.graph_scroll)
        self.stack.addWidget(self.page_graph)
        self.splitter.addWidget(self.right_panel)
        self.splitter.setSizes([400, 900])
    def show_dendrogram(self):
        self.left_panel.hide() 
        self.stack.setCurrentIndex(1)
        self.dendrogram_widget.plot(self.current_query_vec, self.current_recs_data, self.current_input_data)
    def show_list(self):
        self.left_panel.show() 
        self.stack.setCurrentIndex(0)
    def open_details_dialog(self, data):
        d = QDialog(self); d.setWindowTitle("Detalles"); d.resize(700, 600)
        l = QVBoxLayout(d); l.addWidget(QLabel(f"<b>{data.get('title','Sin Título')}</b>"))
        score_pct = int(data.get('score', 0)*100)
        color = "green" if score_pct > 70 else "orange"
        lbl_s = QLabel(f"Similitud: {score_pct}% | {data.get('source', 'N/A')}")
        lbl_s.setStyleSheet(f"font-weight: bold; color: {color}; font-size: 14px;")
        l.addWidget(lbl_s)
        t = QTextEdit(); t.setPlainText(data.get('abstract','')); t.setReadOnly(True); l.addWidget(t)
        h = QHBoxLayout()
        if data.get('link'):
            b = QPushButton("🌐 Abrir Web"); b.clicked.connect(lambda: webbrowser.open(data['link'])); h.addWidget(b)
        bc = QPushButton("Cerrar"); bc.clicked.connect(d.accept); h.addWidget(bc)
        l.addLayout(h); d.exec()
    def browse_csv(self):
        f, _ = QFileDialog.getOpenFileName(self, "CSV", DATA_DIR, "*.csv")
        if f: self.txt_csv_path.setText(f)
    def load_pdf(self):
        f, _ = QFileDialog.getOpenFileName(self, "PDF", "", "*.pdf")
        if f:
            self.lbl_pdf_name.setText(os.path.basename(f))
            self.pdf_worker = PdfWorker(f); self.pdf_worker.finished_signal.connect(self.on_pdf_loaded); self.pdf_worker.start()
    def on_pdf_loaded(self, s, t):
        if s == "success": self.full_extracted_text = t
        else: QMessageBox.critical(self, "Error", t)
    def start_training(self):
        c = self.txt_csv_path.text()
        self.btn_train.setEnabled(False)
        self.train_worker = TrainingWorker(self.recommender, c)
        self.train_worker.log_signal.connect(lambda m: self.txt_log.append(f"> {m}"))
        self.train_worker.finished_signal.connect(self.on_training_finished); self.train_worker.start()
    def on_training_finished(self):
        self.is_ready = True; self.btn_train.setEnabled(True)
        QMessageBox.information(self, "Éxito", "Modelo vectorizado.")
    def start_analysis(self):
        if not self.full_extracted_text or not self.is_ready: return
        self.btn_recommend.setEnabled(False); self.clear_results()
        self.analysis_worker = AnalysisWorker(self.recommender, self.full_extracted_text)
        self.analysis_worker.status_signal.connect(self.status_label.setText)
        self.analysis_worker.result_signal.connect(self.on_analysis_finished)
        self.analysis_worker.error_signal.connect(self.on_analysis_error); self.analysis_worker.start()
    def on_analysis_finished(self, i, r, q):
        self.current_input_data, self.current_recs_data, self.current_query_vec = i, r, q
        self.txt_analysis.setPlainText(f"TÍTULO: {i['title']}\n\nRESUMEN: {i['abstract']}")
        for idx, item in enumerate(r, 1): self.res_layout.addWidget(ResultCard(idx, item, self.open_details_dialog))
        self.btn_recommend.setEnabled(True); self.btn_view_graph.setEnabled(True)
    def on_analysis_error(self, e):
        self.btn_recommend.setEnabled(True); QMessageBox.critical(self, "Error", e)
    def clear_results(self):
        while self.res_layout.count():
            child = self.res_layout.takeAt(0)
            if child.widget(): child.widget().deleteLater()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = MainWindowQt(); w.show()
    sys.exit(app.exec())
