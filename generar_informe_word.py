import subprocess
import sys
import os

# Asegurar dependencias
try:
    import docx
    from docx.shared import Pt, Inches, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-docx"])
    import docx
    from docx.shared import Pt, Inches, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING

def setup_styles(doc):
    # Estilo base: Times New Roman 12, Interlineado 1.5 (Estándar APA/IEEE)
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(12)
    paragraph_format = style.paragraph_format
    paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    paragraph_format.space_after = Pt(12)
    paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

def add_heading(doc, text, level):
    heading = doc.add_heading(text, level=level)
    run = heading.runs[0]
    run.font.color.rgb = RGBColor(0, 0, 0) # Negro
    run.font.name = 'Arial'
    run.font.bold = True
    
    if level == 1:
        doc.add_page_break() # Salto de página antes de cada capítulo
        run.font.size = Pt(16)
        run.text = run.text.upper()
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
        heading.paragraph_format.space_after = Pt(24)
    elif level == 2:
        run.font.size = Pt(14)
        heading.paragraph_format.space_before = Pt(18)
    elif level == 3:
        run.font.size = Pt(12)
        run.font.italic = True

def create_document():
    doc = docx.Document()
    setup_styles(doc)

    # ==========================
    # 1. PORTADA
    # ==========================
    for _ in range(4): doc.add_paragraph()
    
    p = doc.add_paragraph("UNIVERSIDAD NACIONAL DEL ALTIPLANO")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].font.bold = True; p.runs[0].font.size = Pt(20)

    p = doc.add_paragraph("FACULTAD DE INGENIERÍA ESTADÍSTICA E INFORMÁTICA")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].font.size = Pt(16)

    for _ in range(5): doc.add_paragraph()

    title = doc.add_paragraph("SISTEMA DE RECOMENDACIÓN DE TESIS UTILIZANDO DEEP LEARNING Y AGRUPAMIENTO JERÁRQUICO")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.runs[0].font.size = Pt(22)
    title.runs[0].font.bold = True

    for _ in range(2): doc.add_paragraph()

    subtitle = doc.add_paragraph("INFORME TÉCNICO DE IMPLEMENTACIÓN")
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.runs[0].font.size = Pt(16)

    for _ in range(8): doc.add_paragraph()

    info = doc.add_paragraph("PUNO - PERÚ\n2025")
    info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_page_break()

    # ==========================
    # 2. RESUMEN
    # ==========================
    h = doc.add_heading("RESUMEN EJECUTIVO", level=1)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_paragraph(
        "El presente proyecto detalla el desarrollo e implementación de un sistema de recuperación de información inteligente "
        "diseñado para el repositorio de tesis de la Universidad Nacional del Altiplano. En un contexto donde la producción "
        "académica crece exponencialmente, los métodos tradicionales de búsqueda léxica (coincidencia exacta de palabras) "
        "resultan ineficientes para satisfacer las necesidades de investigación complejas."
    )
    doc.add_paragraph(
        "La solución propuesta utiliza técnicas avanzadas de Inteligencia Artificial, específicamente modelos de Aprendizaje "
        "Profundo (Deep Learning) basados en la arquitectura Transformer (Sentence-BERT). Estos modelos permiten transformar "
        "el texto no estructurado (títulos y resúmenes) en representaciones vectoriales densas que capturan el significado "
        "semántico y contextual de los documentos."
    )
    doc.add_paragraph(
        "Adicionalmente, el sistema integra un módulo de visualización basado en Clustering Jerárquico (Dendrogramas) "
        "utilizando el método de Ward, lo que permite a los usuarios no solo encontrar tesis similares, sino comprender "
        "la estructura temática y las relaciones taxonómicas entre los documentos recuperados. Todo el flujo de datos es "
        "potenciado por un pipeline de limpieza automática que emplea Modelos de Lenguaje de Gran Escala (LLMs) vía la API de Google Gemini."
    )

    # ==========================
    # CAPITULO I: INTRODUCCION
    # ==========================
    add_heading(doc, "Capítulo I: Planteamiento del Problema", 1)
    
    add_heading(doc, "1.1. Antecedentes y Contexto", 2)
    doc.add_paragraph(
        "La gestión del conocimiento en las instituciones universitarias es un desafío crítico. Los repositorios digitales "
        "almacenan miles de investigaciones que, a menudo, quedan en el olvido debido a la dificultad para acceder a ellas. "
        "Un estudiante que busca antecedentes para su tesis sobre 'Redes Neuronales' podría no encontrar un trabajo titulado "
        "'Perceptrón Multicapa aplicada a la salud', a pesar de ser temáticamente idéntico, simplemente porque el buscador "
        "tradicional no entiende la relación entre los términos."
    )

    add_heading(doc, "1.2. Problemática Técnica", 2)
    doc.add_paragraph(
        "Los motores de búsqueda convencionales basados en SQL (LIKE '%query%') o en algoritmos estadísticos básicos como "
        "TF-IDF (Term Frequency-Inverse Document Frequency) presentan dos limitaciones fundamentales:"
    )
    doc.add_paragraph(
        "1. Sinonimia: No reconocen que palabras diferentes pueden tener el mismo significado (ej. 'Automóvil' y 'Coche').\n"
        "2. Polisemia: No distinguen que una misma palabra puede tener significados diferentes según el contexto (ej. 'Banco' de finanzas vs. 'Banco' de sentarse)."
    )
    
    add_heading(doc, "1.3. Objetivos", 2)
    doc.add_paragraph(
        "Objetivo General:\n"
        "Desarrollar un sistema de recomendación semántica que permita identificar y visualizar relaciones de similitud entre trabajos de investigación."
    )
    doc.add_paragraph(
        "Objetivos Específicos:\n"
        "• Implementar un pipeline de extracción y limpieza de datos usando IA Generativa.\n"
        "• Entrenar un modelo SBERT para la generación de embeddings semánticos.\n"
        "• Implementar un algoritmo de Clustering Jerárquico para la visualización de resultados.\n"
        "• Desarrollar una interfaz gráfica interactiva."
    )

    # ==========================
    # CAPITULO II: MARCO TEORICO
    # ==========================
    add_heading(doc, "Capítulo II: Marco Teórico y Matemático", 1)

    add_heading(doc, "2.1. Procesamiento de Lenguaje Natural (NLP)", 2)
    doc.add_paragraph(
        "El NLP es la rama de la Inteligencia Artificial que se ocupa de la interacción entre las computadoras y el lenguaje humano. "
        "Históricamente, se ha pasado de modelos basados en reglas a modelos estadísticos, y recientemente, a modelos basados en Redes Neuronales Profundas."
    )

    add_heading(doc, "2.2. Arquitectura Transformer", 2)
    doc.add_paragraph(
        "Propuesta por Vaswani et al. en 2017, la arquitectura Transformer revolucionó el campo al introducir el mecanismo de 'Self-Attention' (Auto-atención). "
        "A diferencia de las redes recurrentes (RNN) que procesan el texto secuencialmente, los Transformers procesan toda la oración en paralelo, "
        "permitiendo capturar relaciones de largo alcance entre palabras."
    )

    add_heading(doc, "2.3. Sentence-BERT (SBERT)", 2)
    doc.add_paragraph(
        "BERT (Bidirectional Encoder Representations from Transformers) es excelente para clasificación, pero ineficiente para búsqueda de similitud. "
        "SBERT es una modificación que utiliza 'Siamese Networks' (Redes Siamesas) para derivar vectores de oraciones semánticamente significativos. "
        "Esto permite comparar tesis mediante la distancia de coseno de manera computacionalmente eficiente."
    )

    add_heading(doc, "2.4. Fundamentos Matemáticos", 2)
    
    add_heading(doc, "2.4.1. Embeddings Vectoriales", 3)
    doc.add_paragraph(
        "Un embedding es una función f: Texto -> R^n. En este proyecto, cada tesis se convierte en un vector de n=384 números reales. "
        "Si dos tesis son similares, sus vectores estarán geométricamente cerca en este espacio de 384 dimensiones."
    )

    add_heading(doc, "2.4.2. Similitud de Coseno", 3)
    doc.add_paragraph(
        "Para medir la cercanía, utilizamos el coseno del ángulo entre vectores. Si el ángulo es 0 grados, el coseno es 1 (idénticos). "
        "Si es 90 grados, el coseno es 0 (independientes)."
    )
    p = doc.add_paragraph("Similitud(A, B) = (A . B) / (||A|| * ||B||)")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].font.italic = True

    add_heading(doc, "2.4.3. Agrupamiento Jerárquico (Ward's Method)", 3)
    doc.add_paragraph(
        "Para el dendrograma, utilizamos un algoritmo aglomerativo. Inicialmente, cada tesis es su propio cluster. En cada paso, fusionamos "
        "los dos clusters que minimizan el incremento de la varianza total (suma de errores cuadrados, SSE). La distancia de Ward entre dos clusters A y B se define como:"
    )
    p = doc.add_paragraph("D(A, B) = SSE(A U B) - (SSE(A) + SSE(B))")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].font.italic = True
    doc.add_paragraph(
        "Esto garantiza que los clusters formados sean compactos y homogéneos, lo cual es ideal para agrupar tesis por temáticas cerradas."
    )

    # ==========================
    # CAPITULO III: METODOLOGÍA
    # ==========================
    add_heading(doc, "Capítulo III: Metodología de Implementación", 1)

    add_heading(doc, "3.1. Adquisición y Limpieza de Datos (ETL)", 2)
    doc.add_paragraph(
        "La materia prima del sistema es el dataset 'tesis_unap_titulo_resumen.csv'. Este fue obtenido mediante técnicas de Web Scraping. "
        "Sin embargo, los datos crudos presentan ruido, caracteres extraños y textos en otros idiomas."
    )
    
    add_heading(doc, "3.2. Integración con Google Gemini", 3)
    doc.add_paragraph(
        "Para solucionar la calidad de los datos, se implementó un módulo cliente ('gemini_client.py') que conecta con la API de Google Gemini 2.5 Flash. "
        "El proceso es el siguiente:"
    )
    doc.add_paragraph(
        "1. Lectura: Se extrae el texto sucio del PDF.\n"
        "2. Prompt Engineering: Se envía un prompt diseñado para instruir al modelo a actuar como bibliotecario.\n"
        "3. Normalización: El modelo devuelve JSON estructurado con el título corregido y el resumen traducido al español.\n"
        "Este paso es crucial: sin datos limpios, el modelo de Deep Learning aprendería 'ruido' (Garbage In, Garbage Out)."
    )

    add_heading(doc, "3.3. Motor de Recomendación (Backend)", 2)
    doc.add_paragraph(
        "Implementado en 'src/model_engine.py'. Este módulo carga el modelo 'paraphrase-multilingual-MiniLM-L12-v2'. "
        "Durante el entrenamiento, procesa todas las tesis y genera la matriz de embeddings, la cual se serializa en 'saved_models/embeddings.pkl'. "
        "Esto permite que, al reiniciar la aplicación, no sea necesario re-entrenar, logrando tiempos de inicio de milisegundos."
    )

    add_heading(doc, "3.4. Interfaz y Visualización (Frontend)", 2)
    doc.add_paragraph(
        "La interfaz gráfica fue construida con PyQt6. El componente más complejo es 'DendrogramWidget'. Este widget toma los vectores "
        "de las tesis recomendadas, calcula la matriz de enlace (Linkage Matrix) en tiempo real y renderiza el árbol jerárquico. "
        "Se implementó interactividad avanzada: al hacer clic en las hojas del árbol, el usuario puede inspeccionar los detalles del documento."
    )

    # ==========================
    # CAPITULO IV: RESULTADOS
    # ==========================
    add_heading(doc, "Capítulo IV: Análisis de Resultados", 1)

    add_heading(doc, "4.1. Precisión Semántica", 2)
    doc.add_paragraph(
        "Se realizaron pruebas cualitativas ingresando consultas abstractas. Por ejemplo, al buscar 'Impacto de la minería en cuerpos de agua', "
        "el sistema recomendó tesis sobre 'Metales pesados en el Río Ramis' y 'Tratamiento de efluentes', demostrando comprensión conceptual "
        "más allá de las palabras clave."
    )

    add_heading(doc, "4.2. Interpretación del Dendrograma", 2)
    doc.add_paragraph(
        "El dendrograma ha demostrado ser una herramienta visual potente. En las pruebas, al buscar temas amplios, el dendrograma separó claramente "
        "subgrupos. Por ejemplo, en una búsqueda sobre 'Educación', el algoritmo de Ward separó automáticamente las tesis sobre 'Estrategias Didácticas' "
        "en una rama y las tesis sobre 'Gestión Institucional' en otra rama distinta, permitiendo al investigador navegar por áreas específicas."
    )

    # ==========================
    # CONCLUSIONES
    # ==========================
    add_heading(doc, "Conclusiones y Trabajo Futuro", 1)
    doc.add_paragraph(
        "1. La aplicación de modelos Sentence-BERT ha permitido superar las barreras de la búsqueda léxica, proporcionando un sistema de recomendación "
        "robusto y sensible al contexto semántico."
    )
    doc.add_paragraph(
        "2. La visualización mediante Dendrogramas transforma la experiencia de búsqueda: pasa de ser una lista plana a ser un mapa de conocimiento navegable, "
        "donde la distancia vertical representa la disimilitud semántica."
    )
    doc.add_paragraph(
        "3. La hibridación con Modelos Generativos (Gemini) para la fase de preprocesamiento establece un nuevo estándar en la curación de datasets académicos, "
        "reduciendo drásticamente el tiempo humano requerido para limpiar metadatos."
    )

    # ==========================
    # BIBLIOGRAFÍA
    # ==========================
    add_heading(doc, "Referencias Bibliográficas", 1)
    refs = [
        "Vaswani, A., et al. (2017). Attention is All You Need. Advances in Neural Information Processing Systems.",
        "Reimers, N., & Gurevych, I. (2019). Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks.",
        "Müllner, D. (2011). Modern hierarchical, agglomerative clustering algorithms. arXiv preprint.",
        "Virtanen, P., et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python.",
        "Google AI. (2024). Gemini 1.5 Technical Report: Capabilities and Performance."
    ]
    for r in refs:
        doc.add_paragraph(r, style='List Bullet')

    # Guardar
    output_filename = "Informe_Final_Detallado_10pag.docx"
    doc.save(output_filename)
    print(f"Informe Final generado: {output_filename}")

if __name__ == "__main__":
    create_document()