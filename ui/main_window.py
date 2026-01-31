import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import os
import webbrowser

# Intentar importar temas modernos
try:
    from ttkthemes import ThemedTk
    HAS_THEMES = True
except ImportError:
    HAS_THEMES = False

from src.model_engine import Recommender
from src.text_processing import extract_text_from_pdf
from src.gemini_client import analyze_text
from src.config import DATA_DIR, GEMINI_API_KEY

class MainWindow:
    def __init__(self):
        # Configuración inicial de la ventana
        if HAS_THEMES:
            self.root = ThemedTk(theme="arc")
        else:
            self.root = tk.Tk()
            
        self.root.title("Sistema de Recomendación - Tesis UNA Puno")
        self.root.geometry("1150x850")
        
        # Estado de datos
        self.current_input_data = {} 
        self.current_recs_data = [] 
        
        # Inicializar lógica
        self.recommender = Recommender()
        self.is_ready = self.recommender.load_models()
        self._setup_styles()
        self._build_ui()
        
        if not self.is_ready:
            messagebox.showwarning("Estado", "Modelos no encontrados. Por favor vaya a la pestaña 'Administrador' y entrene el sistema.")

    def _setup_styles(self):
        style = ttk.Style()
        style.configure("CardTitle.TLabel", font=("Segoe UI", 12, "bold"), foreground="#2c3e50")
        style.configure("CardMeta.TLabel", font=("Segoe UI", 9, "italic"), foreground="#7f8c8d")
        style.configure("Switch.TCheckbutton", font=("Segoe UI", 10, "bold"))

    def _build_ui(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.tab_user = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_user, text="Investigación & Búsqueda")
        self._build_user_tab()
        
        self.tab_admin = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_admin, text="Gestión de Datos")
        self._build_admin_tab()
        
        self.status_var = tk.StringVar(value="Sistema listo.")
        lbl_status = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W, font=("Segoe UI", 9))
        lbl_status.pack(side=tk.BOTTOM, fill=tk.X)

    def _build_admin_tab(self):
        frame = ttk.Frame(self.tab_admin, padding=30)
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="Panel de Entrenamiento (NMF)", font=("Segoe UI", 18, "bold")).pack(pady=10)
        ttk.Label(frame, text="Actualice el motor de recomendación con el dataset de Tesis UNA Puno.").pack()
        
        frm_file = ttk.LabelFrame(frame, text="Dataset Origen", padding=15)
        frm_file.pack(pady=20, fill=tk.X)
        
        self.csv_path = tk.StringVar(value=os.path.join(DATA_DIR, "tesis_unap_titulo_resumen.csv"))
        ttk.Entry(frm_file, textvariable=self.csv_path).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        ttk.Button(frm_file, text="📂 Seleccionar CSV", command=self._browse_csv).pack(side=tk.LEFT)
        
        self.btn_train = ttk.Button(frame, text="▶ INICIAR ENTRENAMIENTO", command=self._start_training, state="normal")
        self.btn_train.pack(pady=10, ipadx=20, ipady=5)
        
        lbl_log = ttk.Label(frame, text="Log de Procesamiento:", font=("Segoe UI", 10, "bold"))
        lbl_log.pack(anchor="w", pady=(20, 5))
        
        self.txt_log = scrolledtext.ScrolledText(frame, height=12, state='disabled', font=("Consolas", 9))
        self.txt_log.pack(fill=tk.BOTH, expand=True)

    def _build_user_tab(self):
        main_paned = ttk.PanedWindow(self.tab_user, orient=tk.HORIZONTAL)
        main_paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # --- IZQUIERDA ---
        left_frame = ttk.Frame(main_paned, width=450)
        main_paned.add(left_frame, weight=1)
        
        # 1. Carga
        grp_load = ttk.LabelFrame(left_frame, text="1. Documento Base", padding=10)
        grp_load.pack(fill=tk.X, pady=5, padx=5)
        
        btn_pdf = ttk.Button(grp_load, text="📄 Cargar PDF", command=self._load_pdf)
        btn_pdf.pack(fill=tk.X, pady=5)
        
        self.lbl_pdf_name = ttk.Label(grp_load, text="Sin archivo seleccionado", foreground="gray")
        self.lbl_pdf_name.pack(anchor="center")

        # 2. Análisis
        grp_gemini = ttk.LabelFrame(left_frame, text="2. Análisis del Documento", padding=10)
        grp_gemini.pack(fill=tk.BOTH, expand=True, pady=5, padx=5)
        
        self.txt_analysis = scrolledtext.ScrolledText(grp_gemini, height=10, width=30, font=("Segoe UI", 10))
        self.txt_analysis.pack(fill=tk.BOTH, expand=True)
        self.txt_analysis.insert(tk.END, "Cargue un PDF y presione Analizar...")
        self.txt_analysis.config(state='disabled')

        self.btn_recommend = ttk.Button(left_frame, text="🔍 ANALIZAR Y BUSCAR", command=self._start_analysis)
        self.btn_recommend.pack(fill=tk.X, padx=5, pady=10, ipady=5)

        # --- DERECHA ---
        right_outer = ttk.Frame(main_paned)
        main_paned.add(right_outer, weight=3)
        
        header_frame = ttk.Frame(right_outer, padding=5)
        header_frame.pack(fill=tk.X)
        
        ttk.Label(header_frame, text="3. Resultados Recomendados (UNA Puno)", font=("Segoe UI", 11, "bold")).pack(side=tk.LEFT)

        # Lista Scrollable
        self.canvas_results = tk.Canvas(right_outer, bg="white")
        scrollbar = ttk.Scrollbar(right_outer, orient="vertical", command=self.canvas_results.yview)
        
        self.scrollable_frame = ttk.Frame(self.canvas_results)
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas_results.configure(scrollregion=self.canvas_results.bbox("all"))
        )

        self.canvas_window = self.canvas_results.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas_results.bind("<Configure>", self._on_canvas_configure)
        self.canvas_results.configure(yscrollcommand=scrollbar.set)
        self.canvas_results.bind_all("<MouseWheel>", self._on_mousewheel)

        self.canvas_results.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    # --- Eventos de UI ---
    
    def _on_canvas_configure(self, event):
        self.canvas_results.itemconfig(self.canvas_window, width=event.width)

    def _on_mousewheel(self, event):
        self.canvas_results.yview_scroll(int(-1*(event.delta/120)), "units")

    def _refresh_results_view(self):
        self._clear_results()
        
        # 1. Actualizar Cuadro de Análisis
        if self.current_input_data:
            self.txt_analysis.config(state='normal')
            self.txt_analysis.delete("1.0", tk.END)
            
            title = self.current_input_data.get('title', 'Sin Título')
            abstract = self.current_input_data.get('abstract', '')
            
            self.txt_analysis.insert(tk.END, f"TÍTULO: {title}\n\nRESUMEN:\n{abstract}")
            self.txt_analysis.config(state='disabled')

        # 2. Actualizar Lista de Resultados
        if not self.current_recs_data:
            return
            
        for i, r in enumerate(self.current_recs_data, 1):
            self._create_result_card(i, r)

    def _clear_results(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

    def _create_result_card(self, index, data):
        card = ttk.Frame(self.scrollable_frame, style="Card.TFrame", padding=10)
        card.pack(fill=tk.X, pady=5, padx=5)
        
        card_inner = tk.Frame(card, bg="white", bd=1, relief="solid")
        card_inner.pack(fill=tk.X, expand=True)
        
        content = tk.Frame(card_inner, bg="white", padx=15, pady=10)
        content.pack(fill=tk.X, expand=True)
        
        d_title = data.get('title', 'Sin Título')
        d_abstract = data.get('abstract', '')

        # Título
        lbl_title = tk.Label(content, text=f"{index}. {d_title}", 
                             font=("Segoe UI", 11, "bold"), fg="#2980b9", bg="white", 
                             anchor="w", justify="left", wraplength=500, cursor="hand2")
        lbl_title.pack(fill=tk.X)
        lbl_title.bind("<Button-1>", lambda e: self._open_details(data))
        
        # Metadata
        meta_frame = tk.Frame(content, bg="white")
        meta_frame.pack(fill=tk.X, pady=2)
        
        score_percent = int(data['score'] * 100)
        color_score = "#27ae60" if score_percent > 70 else "#f39c12"
        
        tk.Label(meta_frame, text=f"Fuente: {data.get('source', 'N/A')}", 
                 font=("Segoe UI", 9, "italic"), fg="#7f8c8d", bg="white").pack(side=tk.LEFT)
        tk.Label(meta_frame, text=f" • Similitud: {score_percent}%", 
                 font=("Segoe UI", 9, "bold"), fg=color_score, bg="white").pack(side=tk.LEFT)

        # Snippet
        snippet = d_abstract[:250] + "..." if len(d_abstract) > 250 else d_abstract
        tk.Label(content, text=snippet, font=("Segoe UI", 9), 
                 fg="#34495e", bg="white", wraplength=600, justify="left", anchor="w").pack(fill=tk.X, pady=5)

        # Botones
        btn_frame = tk.Frame(content, bg="white")
        btn_frame.pack(fill=tk.X, pady=(5, 0))
        
        btn_details = ttk.Button(btn_frame, text="📖 Leer Completo", command=lambda: self._open_details(data))
        btn_details.pack(side=tk.LEFT, padx=(0, 10))
        
        link = data.get('link', '')
        if link and isinstance(link, str) and link.startswith("http"):
            btn_link = ttk.Button(btn_frame, text="🌐 Web", command=lambda: webbrowser.open(link))
            btn_link.pack(side=tk.LEFT)

    def _open_details(self, data):
        top = tk.Toplevel(self.root)
        top.title("Detalles de Tesis")
        top.geometry("700x600")
        
        d_title = data.get('title', 'Sin Título')
        d_abstract = data.get('abstract', '')
        
        tk.Label(top, text=d_title, font=("Segoe UI", 14, "bold"), fg="#2c3e50", wraplength=650, pady=15).pack(fill=tk.X)
        
        info_frame = ttk.Frame(top, padding=10)
        info_frame.pack(fill=tk.X)
        ttk.Label(info_frame, text=f"Fuente: {data.get('source', 'N/A')}", font=("Segoe UI", 10, "italic")).pack(anchor="w")
        ttk.Label(info_frame, text=f"Similitud: {data['score']:.4f}", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        
        txt_abstract = scrolledtext.ScrolledText(top, height=15, font=("Segoe UI", 11), padx=10, pady=10)
        txt_abstract.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        txt_abstract.insert(tk.END, d_abstract)
        txt_abstract.config(state='disabled')
        
        btn_close = ttk.Button(top, text="Cerrar", command=top.destroy)
        btn_close.pack(side=tk.BOTTOM, pady=10)

    # --- Lógica ---

    def _browse_csv(self):
        f = filedialog.askopenfilename(filetypes=[("CSV", "*.csv")], initialdir=DATA_DIR)
        if f: self.csv_path.set(f)

    def _log(self, msg):
        def _write():
            self.txt_log.config(state='normal')
            self.txt_log.insert(tk.END, f"> {msg}\n")
            self.txt_log.see(tk.END)
            self.txt_log.config(state='disabled')
        self.root.after(0, _write)

    def _load_pdf(self):
        f = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if f:
            self.lbl_pdf_name.config(text=os.path.basename(f), foreground="black")
            threading.Thread(target=self._read_pdf_thread, args=(f,), daemon=True).start()

    def _read_pdf_thread(self, path):
        self.status_var.set("Leyendo PDF...")
        text = extract_text_from_pdf(path)
        if text:
            def _finish():
                self.full_extracted_text = text
                self.status_var.set("PDF cargado.")
                messagebox.showinfo("Carga", f"Texto extraído: {len(text)} caracteres.")
            self.root.after(0, _finish)
        else:
            self.root.after(0, lambda: messagebox.showerror("Error", "Fallo al leer PDF."))

    def _start_training(self):
        csv = self.csv_path.get()
        if not csv: return
        self.btn_train.config(state='disabled')
        threading.Thread(target=self._train_thread, args=(csv,), daemon=True).start()

    def _train_thread(self, csv_path):
        try:
            self.recommender.train_model(csv_path, status_callback=self._log)
            self.is_ready = True
            self.root.after(0, lambda: messagebox.showinfo("Éxito", "Modelo entrenado."))
        except Exception as e:
            self._log(f"ERROR: {e}")
        finally:
            self.root.after(0, lambda: self.btn_train.config(state='normal'))

    def _start_analysis(self):
        if not hasattr(self, 'full_extracted_text'): return
        if not self.is_ready: return

        self.btn_recommend.config(state='disabled')
        self._clear_results()
        
        lbl_loading = tk.Label(self.scrollable_frame, text="⏳ Procesando...", font=("Segoe UI", 12))
        lbl_loading.pack(pady=20)
        
        threading.Thread(target=self._analysis_thread, daemon=True).start()

    def _analysis_thread(self):
        try:
            self.root.after(0, lambda: self.status_var.set("1/2: Analizando PDF con Gemini (Español)..."))
            
            # 1. Analizar
            title, abstract = analyze_text(self.full_extracted_text)
            
            self.current_input_data = {
                'title': title,
                'abstract': abstract
            }
            
            # 2. Recomendar
            self.root.after(0, lambda: self.status_var.set("2/2: Buscando similitudes..."))
            recs = self.recommender.get_recommendations(abstract)
            self.current_recs_data = recs 
            
            self.root.after(0, self._refresh_results_view)
            self.root.after(0, lambda: self.status_var.set("¡Análisis completado!"))
            self.root.after(0, lambda: self.btn_recommend.config(state='normal'))

        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", str(e)))
            self.root.after(0, lambda: self.btn_recommend.config(state='normal'))

    def run(self):
        self.root.mainloop()