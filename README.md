# document-similarity-analyzer

![Status](https://img.shields.io/badge/Status-Stable-success)
![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Deep Learning](https://img.shields.io/badge/AI-Deep_Learning-orange)
![Framework](https://img.shields.io/badge/GUI-PyQt6-green)

Herramienta avanzada de análisis de similitud documental y agrupamiento (clustering) utilizando NMF y procesamiento de lenguaje natural. Incluye una interfaz gráfica para la visualización de dendrogramas y generación de informes automáticos de tesis y artículos científicos.

Este proyecto implementa un sistema de recomendación semántica para tesis (dataset UNA Puno), utilizando **Inteligencia Artificial (Transformers)** para entender el *significado* y el *contexto* de la investigación.

---

## 🚀 Características Principales ("Gozu Features")

*   **🔍 Búsqueda 100% Semántica (Deep Learning):** Utiliza modelos **SBERT (Sentence-BERT)** para transformar textos en vectores matemáticos de 384 dimensiones. Encuentra tesis relacionadas conceptualmente, incluso si no comparten las mismas palabras.
*   **🤖 Extracción Inteligente (LLM):** Integración con **Google Gemini 2.5** para leer PDFs, ignorar encabezados irrelevantes y extraer/traducir quirúrgicamente el Título y Resumen.
*   **📊 Visualización Jerárquica Interactiva:** Incluye un **Dendrograma** dinámico generado con `Scipy` y `Matplotlib` que muestra visualmente cómo se agrupan las tesis por familias temáticas.
*   **⚡ Motor Optimizado:** Cálculo de similitud de cosenos vectorizado con `PyTorch` para respuestas en milisegundos.
*   **🎨 Interfaz Gráfica Moderna:** Desarrollada en **PyQt6** con diseño responsivo, paneles colapsables y visualización de datos enriquecida.

---

## 🛠️ Stack Tecnológico

| Componente | Tecnología | Uso |
| :--- | :--- | :--- |
| **Lenguaje** | Python 3.10 | Núcleo del sistema. |
| **Embeddings** | `sentence-transformers` | Modelo `paraphrase-multilingual-MiniLM-L12-v2`. |
| **Cálculo Tensorial** | `PyTorch` / `Numpy` | Operaciones matemáticas de alta velocidad. |
| **Extracción PDF** | `PyPDF2` + `Google Gemini` | Lectura de binarios y limpieza con IA Generativa. |
| **GUI** | `PyQt6` | Interfaz de escritorio robusta. |
| **Visualización** | `Matplotlib` + `Scipy` | Generación del Dendrograma (Ward Linkage Clustering). |

---

## 📦 Instalación

1.  **Clonar el repositorio:**
    ```bash
    git clone <tu-repo>
    cd machine_learning
    ```

2.  **Instalar dependencias:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configurar API Key:**
    *   Asegúrate de tener tu API Key de Gemini en `src/config.py`.

---

## ▶️ Ejecución

### 1. Entrenamiento (Vectorización)
Antes de usar el sistema, debes convertir el dataset de tesis en vectores semánticos:
*   Desde la GUI: Pestaña "Gestión de Datos" -> **Iniciar Procesamiento**.
*   Desde consola:
    ```bash
    python train_headless.py
    ```

### 2. Iniciar Aplicación
```bash
python main.py
```

---

## 📸 Uso del Sistema

1.  **Cargar PDF:** Sube tu borrador de tesis o artículo.
2.  **Análisis:** El sistema extrae el contenido y lo convierte en un vector.
3.  **Resultados:** Recibe una lista rankeada por similitud semántica.
4.  **Dendrograma:** Haz clic en "Ver Mapa Jerárquico" para ver tu documento conectado visualmente con sus "parientes" académicos.

---
*Desarrollado para el curso de Aprendizaje Máquina - UNA Puno.*
