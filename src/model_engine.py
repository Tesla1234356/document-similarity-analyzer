import os
import pickle
import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer, util
from src.config import MODELS_DIR, TRANSFORMER_MODEL
from src.text_processing import clean_text

class Recommender:
    def __init__(self):
        # Rutas de persistencia
        self.path_embeddings = os.path.join(MODELS_DIR, 'embeddings.pkl')
        self.path_df = os.path.join(MODELS_DIR, 'metadata.pkl')
        
        # Estado interno
        self.model = None
        self.embeddings = None
        self.df = None
        
    def train_model(self, csv_path, status_callback=None):
        """
        Genera Embeddings Semánticos usando Deep Learning (SBERT).
        """
        if not os.path.exists(csv_path):
            raise FileNotFoundError("Archivo CSV no encontrado.")
            
        # 1. Carga de datos
        if status_callback: status_callback("Cargando CSV de tesis...")
        df = pd.read_csv(csv_path)
        
        # Normalización de columnas
        if 'titulo' in df.columns and 'title' not in df.columns:
            df.rename(columns={'titulo': 'title'}, inplace=True)
        
        # Validar columna 'abstract'
        if 'abstract' not in df.columns:
            col = next((c for c in df.columns if 'desc' in c or 'text' in c or 'resumen' in c), None)
            if col: df['abstract'] = df[col]
            else: raise ValueError("El CSV requiere columna 'abstract' o 'resumen'.")
            
        df = df.dropna(subset=['abstract'])
        
        # 2. Preparación del Texto para Deep Learning
        # A diferencia de TF-IDF, los Transformers prefieren texto con estructura gramatical.
        # Combinamos Título + Abstract para tener el contexto completo.
        if status_callback: status_callback("Preparando textos para encoding...")
        df['title'] = df['title'].fillna('')
        df['abstract'] = df['abstract'].fillna('')
        
        # Texto combinado para generar el vector
        # Formato: "TITULO: ... RESUMEN: ..." ayuda al modelo a distinguir partes
        df['combined_text'] = "TITULO: " + df['title'] + ". RESUMEN: " + df['abstract']
        
        texts_to_encode = df['combined_text'].tolist()
        
        # 3. Carga del Modelo Transformer
        if status_callback: status_callback(f"Cargando modelo Deep Learning ({TRANSFORMER_MODEL})...")
        self.model = SentenceTransformer(TRANSFORMER_MODEL)
        
        # 4. Generación de Embeddings (Encoding)
        if status_callback: status_callback(f"Generando vectores para {len(texts_to_encode)} documentos...")
        # batch_size ajustado para velocidad/memoria
        self.embeddings = self.model.encode(texts_to_encode, batch_size=32, show_progress_bar=False, convert_to_numpy=True)
        
        # 5. Guardar
        if status_callback: status_callback("Guardando matriz de embeddings (.pkl)...")
        self.df = df
        
        with open(self.path_embeddings, 'wb') as f: pickle.dump(self.embeddings, f)
        with open(self.path_df, 'wb') as f: pickle.dump(self.df, f)
        
        return True

    def load_models(self):
        """Carga los embeddings pre-calculados y el modelo."""
        try:
            # Cargar modelo Transformer (si no está cargado)
            if self.model is None:
                self.model = SentenceTransformer(TRANSFORMER_MODEL)
                
            # Cargar datos guardados
            if os.path.exists(self.path_embeddings) and os.path.exists(self.path_df):
                with open(self.path_embeddings, 'rb') as f: self.embeddings = pickle.load(f)
                with open(self.path_df, 'rb') as f: self.df = pickle.load(f)
                return True
            else:
                return False
        except Exception as e:
            print(f"Error cargando modelos: {e}")
            return False
            
    def get_recommendations(self, query_text, top_n=10):
        """
        Búsqueda Semántica usando Similitud de Coseno sobre Embeddings.
        Retorna resultados y el vector de la consulta.
        """
        if self.model is None or self.embeddings is None:
            raise Exception("Modelos no cargados. Entrene el sistema primero.")
            
        # 1. Vectorizar la consulta (Query)
        query_embedding = self.model.encode([query_text], convert_to_numpy=True)
        # query_embedding es shape (1, 384)
        
        # 2. Calcular Similitud de Coseno
        similarities = util.cos_sim(query_embedding, self.embeddings)[0].cpu().numpy()
        
        # 3. Ranking
        top_indices = similarities.argsort()[::-1][:top_n]
        
        results = []
        for idx in top_indices:
            score = similarities[idx]
            row = self.df.iloc[idx]
            
            # Recuperar el vector individual de esta tesis para graficar
            doc_vec = self.embeddings[idx]
            
            results.append({
                'title': row.get('title', 'Sin Título'),
                'abstract': row.get('abstract', ''), 
                'source': row.get('fuente', 'Tesis UNA'),
                'link': row.get('link', ''),
                'score': round(float(score), 4),
                'vector': doc_vec  # <--- NUEVO: Vector para el dendrograma
            })
            
        return results, query_embedding[0] # Retornamos también el vector del query plano
