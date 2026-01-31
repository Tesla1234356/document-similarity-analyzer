from src.model_engine import Recommender
import os

def train():
    print("Iniciando entrenamiento headless...")
    rec = Recommender()
    csv_path = os.path.join("data", "tesis_unap_titulo_resumen.csv")
    
    try:
        rec.train_model(csv_path, status_callback=print)
        print("¡Entrenamiento completado exitosamente!")
    except Exception as e:
        print(f"Error fatal: {e}")

if __name__ == "__main__":
    train()