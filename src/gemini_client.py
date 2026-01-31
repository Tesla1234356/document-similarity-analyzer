import google.generativeai as genai
from src.config import GEMINI_API_KEY, GEMINI_MODEL_NAME

def configure_genai():
    """Valida y configura la API Key."""
    if not GEMINI_API_KEY or "API_KEY" in GEMINI_API_KEY:
        raise ValueError("La API Key de Gemini no está configurada en src/config.py")
    genai.configure(api_key=GEMINI_API_KEY)

def analyze_text(text_content):
    """
    Envía el texto a Gemini.
    OBJETIVO: Extraer título y resumir en ESPAÑOL.
    """
    configure_genai()
    
    # Lista de modelos a intentar en orden de preferencia
    candidate_models = [
        "models/gemini-2.5-flash",  # Prioridad 1
        "models/gemini-2.0-flash",  # Prioridad 2
        "models/gemini-2.5-pro",    # Prioridad 3
        "gemini-2.5-flash",         
        "gemini-2.0-flash"
    ]
    
    last_exception = None
    
    for model_name in candidate_models:
        try:
            print(f"Intentando usar modelo: {model_name}...")
            model = genai.GenerativeModel(model_name)
            
            # Prompt para Español - Optimizado para TESIS y ARTÍCULOS
            prompt = (
                "Actúa como un experto bibliotecario y analista de documentos académicos. "
                "Tu tarea es EXTRAER la información clave del siguiente texto crudo obtenido de un PDF (Tesis o Artículo).\n"
                "\n"
                "OBJETIVOS:\n"
                "1. EXTRAER EL TÍTULO: Identifica el título principal del trabajo.\n"
                "   - EN TESIS: El título suele estar en la PORTADA, centrado, después de la Universidad/Facultad y antes del autor.\n"
                "   - Ignora frases administrativas como 'Tesis para optar el título de...', 'Universidad Nacional...', etc.\n"
                "   - SI ESTÁ EN INGLÉS U OTRO IDIOMA: TRADÚCELO AL ESPAÑOL.\n"
                "2. EXTRAER EL RESUMEN: Busca la sección 'Resumen', 'Abstract' o 'Sumario' en todo el texto provisto.\n"
                "   - EN TESIS: El resumen puede estar en las páginas 5-20, después del índice o dedicatoria.\n"
                "   - SI EXISTE 'RESUMEN' (Español): Extráelo tal cual.\n"
                "   - SI SOLO HAY 'ABSTRACT' (Inglés): TRADÚCELO AL ESPAÑOL PROFESIONALMENTE.\n"
                "   - SI NO HAY NINGUNO: Genera un resumen analítico en español basado en la introducción y conclusiones.\n"
                "\n"
                "FORMATO DE SALIDA (Texto plano):\n"
                "TITULO: <Título en Español>\n"
                "RESUMEN: <Resumen en Español>\n"
                "\n"
                "TEXTO A ANALIZAR:\n"
                f"{text_content[:60000]}" # Aumentado a ~60k chars para cubrir ~20 páginas
            )
            
            response = model.generate_content(prompt)
            response_text = response.text
            
            # Parseo de la respuesta (Más robusto)
            title = "Título Desconocido"
            abstract = "Resumen no disponible."
            
            lines = response_text.split('\n')
            current_section = None
            abstract_lines = []
            
            for line in lines:
                clean_line = line.strip()
                if not clean_line: continue
                
                # Detectar etiquetas (incluso si el modelo desobedece y usa bold)
                upper_line = clean_line.upper().replace("*", "")
                
                if upper_line.startswith("TITULO:"):
                    # Extraer todo lo que sigue a "TITULO:"
                    parts = clean_line.split(":", 1)
                    if len(parts) > 1:
                        title = parts[1].strip().replace("*", "")
                    current_section = "title"
                    
                elif upper_line.startswith("RESUMEN:"):
                    # Extraer lo que sigue a "RESUMEN:"
                    parts = clean_line.split(":", 1)
                    if len(parts) > 1 and parts[1].strip():
                        abstract_lines.append(parts[1].strip())
                    current_section = "abstract"
                    
                elif current_section == "abstract":
                    # Acumular líneas del abstract (multilinea)
                    abstract_lines.append(clean_line)
            
            if abstract_lines:
                abstract = " ".join(abstract_lines)
            
            # Limpieza final
            title = title.replace("\n", " ").strip()
                     
            return title, abstract

        except Exception as e:
            print(f"Fallo con {model_name}: {e}")
            last_exception = e
            continue 

    error_msg = f"No se pudo conectar con ningún modelo de Gemini. Error final: {str(last_exception)}"
    raise Exception(error_msg)