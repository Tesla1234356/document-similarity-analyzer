import os

# --- Configuración de Rutas ---
# Obtenemos la ruta absoluta del directorio raíz del proyecto
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_DIR = os.path.join(BASE_DIR, 'data')
MODELS_DIR = os.path.join(BASE_DIR, 'saved_models')

# Crear directorios si no existen (Robustez)
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)

# --- Configuración de Google Gemini ---
# IMPORTANTE: Reemplazar con la API Key real para que funcione la traducción
GEMINI_API_KEY = "AIzaSyDKqpmmSFiu92d5so-lr3kz_2EI54uc9Kc" 
GEMINI_MODEL_NAME = "models/gemini-2.5-flash" 

# --- Hiperparámetros de Machine Learning (Deep Learning) ---
TRANSFORMER_MODEL = 'paraphrase-multilingual-MiniLM-L12-v2' # Modelo SBERT Multilingüe
RANDOM_STATE = 42
SPACY_MODEL = "es_core_news_md" # Aún útil para limpiezas básicas