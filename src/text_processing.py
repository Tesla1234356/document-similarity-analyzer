import spacy
import PyPDF2
from src.config import SPACY_MODEL

# Variable global para cargar el modelo solo una vez (Singleton)
_nlp = None

def load_spacy_model():
    """
    Carga el modelo de SpaCy de manera diferida.
    Desactiva componentes pesados (parser, ner) para mayor velocidad.
    """
    global _nlp
    if _nlp is None:
        try:
            _nlp = spacy.load(SPACY_MODEL, disable=['parser', 'ner'])
        except OSError:
            raise OSError(f"No se encontró el modelo '{SPACY_MODEL}'. Ejecute: python -m spacy download {SPACY_MODEL}")
    return _nlp

def clean_text(text):
    """
    Preprocesa un texto individual.
    Útil para inferencia (cuando el usuario busca una recomendación).
    """
    if not text or not isinstance(text, str):
        return ""
    
    nlp = load_spacy_model()
    doc = nlp(text.lower())
    
    # Filtrado de tokens: Sin stopwords, puntuación o números
    tokens = [
        token.lemma_ 
        for token in doc 
        if not token.is_stop and not token.is_punct and not token.like_num and len(token.text) > 2
    ]
    
    return " ".join(tokens)

def extract_text_from_pdf(pdf_path, max_pages=25):
    """
    Extrae texto de un PDF.
    Limitado a 'max_pages' (default 25) para asegurar captura de Resumen en Tesis.
    """
    text_content = ""
    try:
        with open(pdf_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            # Iterar solo hasta el límite de páginas
            limit = min(len(reader.pages), max_pages)
            for i in range(limit):
                page_text = reader.pages[i].extract_text()
                if page_text:
                    text_content += page_text + "\n"
    except Exception as e:
        print(f"Error leyendo PDF: {e}")
        return None
        
    return text_content.strip()