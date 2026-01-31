from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

def create_report():
    doc = Document()

    # --- Estilos Globales ---
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)

    # --- Título Principal ---
    title_paragraph = doc.add_paragraph()
    title_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title_paragraph.add_run('Informe Técnico: Sistema de Recomendación de Tesis\n')
    run.bold = True
    run.font.size = Pt(18)
    run.font.color.rgb = RGBColor(0, 51, 102) # Azul oscuro

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.add_run('Basado en Deep Learning y Semántica Vectorial\n').italic = True
    subtitle.add_run('Universidad Nacional del Altiplano - Puno\n')
    subtitle.add_run('Curso: Aprendizaje Máquina')
    
    doc.add_page_break()

    # --- 1. Introducción ---
    doc.add_heading('1. Introducción y Objetivo', level=1)
    p = doc.add_paragraph(
        "El presente proyecto tiene como objetivo desarrollar un sistema de recomendación avanzado "
        "capaz de identificar similitudes temáticas entre documentos académicos (tesis y artículos) "
        "superando las limitaciones de los buscadores tradicionales por palabras clave. "
        "Para ello, se ha implementado una arquitectura basada en Deep Learning (Aprendizaje Profundo), "
        "específicamente utilizando modelos Transformers para la generación de Embeddings Semánticos."
    )
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # --- 2. Arquitectura Tecnológica ---
    doc.add_heading('2. Arquitectura y Tecnologías ("Stack")', level=1)
    doc.add_paragraph("El sistema integra las siguientes tecnologías de vanguardia:")

    table = doc.add_table(rows=1, cols=2)
    table.style = 'Light Shading Accent 1'
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Componente'
    hdr_cells[1].text = 'Tecnología / Librería'

    data = [
        ("Lenguaje de Programación", "Python 3.10"),
        ("Interfaz Gráfica (Frontend)", "PyQt6 (Qt Framework) con temas modernos"),
        ("Motor de Deep Learning", "Sentence-Transformers (SBERT) + PyTorch"),
        ("Modelo Pre-entrenado", "paraphrase-multilingual-MiniLM-L12-v2"),
        ("Modelo de Lenguaje (LLM)", "Google Gemini 2.5 Flash (API)"),
        ("Visualización de Datos", "Matplotlib + Scipy (Clustering Jerárquico)"),
        ("Procesamiento de PDF", "PyPDF2 (Extracción cruda)"),
        ("Limpieza de Texto", "SpaCy (Lemmatización - uso auxiliar)")
    ]

    for item, tech in data:
        row_cells = table.add_row().cells
        row_cells[0].text = item
        row_cells[1].text = tech

    # --- 3. Estructura del Proyecto ---
    doc.add_heading('3. Estructura del Código', level=1)
    doc.add_paragraph("La organización del proyecto sigue una arquitectura modular:")

    tree_text = (
        "machine_learning/\n"
        "├── main.py                # Punto de entrada de la aplicación\n"
        "├── generar_informe.py     # Script de generación de reportes\n"
        "├── train_headless.py      # Script de entrenamiento sin GUI\n"
        "├── data/                  # Almacenamiento de Datasets (CSV)\n"
        "├── saved_models/          # Persistencia de modelos (.pkl)\n"
        "├── src/\n"
        "│   ├── gemini_client.py   # Cliente API Google Gemini 2.5\n"
        "│   ├── model_engine.py    # Lógica de SBERT y Coseno\n"
        "│   ├── text_processing.py # Funciones PyPDF2 y SpaCy\n"
        "│   └── config.py          # Variables de entorno y rutas\n"
        "└── ui/\n"
        "    ├── main_window.py     # Lógica principal de la GUI\n"
        "    └── dendrogram_widget.py # Componente visual de Matplotlib"
    )
    
    p_code = doc.add_paragraph()
    run_code = p_code.add_run(tree_text)
    run_code.font.name = 'Consolas'
    run_code.font.size = Pt(9)

    # --- 4. Metodología de Implementación ---
    doc.add_heading('4. Flujo de Procesamiento (Pipeline)', level=1)
    
    doc.add_heading('4.1. Extracción y Limpieza (Google Gemini)', level=2)
    doc.add_paragraph(
        "El sistema no procesa el PDF crudo directamente en el motor de búsqueda. "
        "Primero, utiliza la API de Google Gemini (modelos Flash 2.5/2.0) para leer el texto extraído "
        "con PyPDF2. Gemini actúa como un 'agente inteligente' que identifica y extrae exclusivamente el "
        "TÍTULO y el RESUMEN, traduciéndolos al español si es necesario. Esto garantiza que el ruido "
        "(bibliografía, agradecimientos, índices) no afecte la calidad de la recomendación."
    )

    doc.add_heading('4.2. Vectorización (SBERT Embeddings)', level=2)
    doc.add_paragraph(
        "El núcleo del sistema es el modelo 'paraphrase-multilingual-MiniLM-L12-v2'. "
        "Este modelo Transformer convierte el texto combinado (Título + Resumen) en un vector numérico denso "
        "de 384 dimensiones. A diferencia de técnicas antiguas como TF-IDF o Bag-of-Words, SBERT preserva "
        "el contexto gramatical y semántico. No se requiere lemmatización agresiva (stemming) ya que "
        "el modelo entiende oraciones completas."
    )

    doc.add_heading('4.3. Cálculo de Similitud', level=2)
    doc.add_paragraph(
        "Se utiliza la Similitud del Coseno (Cosine Similarity) para medir el ángulo entre el vector del documento "
        "del usuario y los vectores de las tesis en la base de datos. "
        "El cálculo es extremadamente rápido gracias a la implementación vectorizada sobre tensores de PyTorch/NumPy."
    )

    # --- 5. Visualización Avanzada ---
    doc.add_heading('5. Visualización Jerárquica (Dendrograma)', level=1)
    doc.add_paragraph(
        "Para ofrecer una explicación visual de los resultados, se implementó un Dendrograma Interactivo. "
        "Utilizando el algoritmo de 'Ward Linkage' de Scipy, el sistema agrupa las tesis recomendadas en un árbol "
        "jerárquico. Esto permite al usuario ver no solo qué tesis son similares a la suya, sino cómo "
        "se agrupan esas tesis entre sí por sub-temas o familias conceptuales."
    )
    
    # --- 6. Conclusiones ---
    doc.add_heading('6. Conclusiones', level=1)
    doc.add_paragraph(
        "El sistema desarrollado representa un salto cualitativo respecto a búsquedas tradicionales en la UNA Puno. "
        "La integración de Deep Learning permite descubrir relaciones ocultas entre investigaciones. "
        "La interfaz gráfica en PyQt6 asegura que esta tecnología compleja sea accesible, mientras que "
        "el uso de Google Gemini automatiza la ingesta de datos no estructurados (PDFs), reduciendo "
        "drásticamente el trabajo manual del usuario."
    )

    # Guardar
    file_name = 'Informe_Tecnico_DeepLearning.docx'
    try:
        doc.save(file_name)
        print(f"Informe generado exitosamente: {os.path.abspath(file_name)}")
    except PermissionError:
        print(f"Error: No se pudo guardar '{file_name}'. Asegúrese de que el archivo no esté abierto.")

if __name__ == "__main__":
    create_report()