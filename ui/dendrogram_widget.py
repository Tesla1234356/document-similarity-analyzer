import matplotlib
matplotlib.use('QtAgg')
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from scipy.cluster.hierarchy import dendrogram, linkage
import numpy as np
from PyQt6.QtWidgets import QWidget, QVBoxLayout
from PyQt6.QtGui import QCursor
from PyQt6.QtCore import Qt

class DendrogramWidget(QWidget):
    def __init__(self, parent=None, on_click_callback=None):
        super().__init__(parent)
        self.on_click_callback = on_click_callback
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        
        self.figure = Figure(figsize=(15, 10), dpi=100, facecolor='#f8f9fa')
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.layout.addWidget(self.canvas)
        self.ax = self.figure.add_subplot(111)
        
        self.figure.subplots_adjust(bottom=0.2, top=0.90, left=0.05, right=0.95)
        
        self.canvas.mpl_connect('pick_event', self.on_pick)
        self.leaf_map = {} 

    def plot(self, query_vec, results, query_data=None):
        """
        Dibuja el dendrograma. Ahora recibe query_data para el click en (TU PDF).
        """
        self.ax.clear()
        self.leaf_map = {} 
        self.ax.set_facecolor('white')
        
        if not results:
            self.ax.text(0.5, 0.5, "No hay datos para graficar", ha='center')
            self.canvas.draw()
            return

        # 1. Preparar Datos
        vectors = [query_vec]
        labels = ["(TU PDF)"] 
        # Asociamos query_data al primer índice
        real_data = [query_data] 
        
        for r in results:
            vectors.append(r['vector'])
            title = r['title']
            short = (title[:18] + '..') if len(title) > 18 else title
            labels.append(short)
            real_data.append(r)

        X = np.array(vectors)

        # 2. Linkage
        Z = linkage(X, method='ward')

        # 3. Dendrograma
        ddata = dendrogram(
            Z,
            labels=labels,
            ax=self.ax,
            orientation='top', 
            leaf_rotation=0,
            leaf_font_size=9,
            color_threshold=None,
            above_threshold_color='#95a5a6'
        )

        self.ax.set_title("Mapa de Similitud Semántica (Click en las cajas para ver detalle)", 
                          fontsize=14, fontweight='bold', color='#2c3e50', pad=25)
        self.ax.set_ylabel("Distancia (Diferencia)", fontsize=10)
        self.ax.spines['top'].set_visible(False)
        self.ax.spines['right'].set_visible(False)

        # 4. Aplicar Cajas
        xtick_labels = self.ax.get_xticklabels()
        leaves_indices = ddata['leaves']
        
        for i, lbl in enumerate(xtick_labels):
            original_index = leaves_indices[i]
            data_obj = real_data[original_index]
            
            lbl.set_picker(True)
            lbl.set_ha('center')
            
            if original_index == 0:
                lbl.set_color('#c0392b')
                lbl.set_fontweight('bold')
                lbl.set_bbox(dict(facecolor='#fadbd8', edgecolor='#c0392b', boxstyle='round,pad=0.5', alpha=1.0, linewidth=1.5))
            else:
                lbl.set_color('#2c3e50')
                lbl.set_bbox(dict(facecolor='white', edgecolor='#bdc3c7', boxstyle='round,pad=0.4', alpha=1.0, linewidth=1))
            
            self.leaf_map[lbl] = data_obj

        self.figure.tight_layout()
        self.canvas.draw()

    def on_pick(self, event):
        artist = event.artist
        if artist in self.leaf_map:
            data = self.leaf_map[artist]
            # Ahora data para (TU PDF) ya no es None
            if data and self.on_click_callback:
                self.on_click_callback(data)
