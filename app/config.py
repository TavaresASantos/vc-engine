import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass
class Config:
    JWT_TOKEN: str = os.getenv("JWT_TOKEN", "default-token")
    API_URL: str = os.getenv("API_URL", "http://localhost:3000/events")
    MODEL_PATH: str = os.getenv("MODEL_PATH", "yolov8n.pt")
    LINE_POSITION: float = float(os.getenv("LINE_Y", 0.5))  # Porcentagem da altura do frame (0.0 a 1.0)
    
    # Configurações de Detecção
    CONFIDENCE: float = 0.3
    TRACKER: str = "botsort.yaml"  # Integrado na Ultralytics (Evolução do SORT/DeepSORT)

import requests
import logging
from typing import Dict, Any

class EventNotifier:
    def __init__(self, config: Config):
        self.config = config
        self.headers = {
            "Authorization": f"Bearer {self.config.JWT_TOKEN}",
            "Content-Type": "application/json"
        }
        self.logger = logging.getLogger("EventNotifier")

    def send_event(self, track_id: int, direction: str):
        payload = {
            "event_type": "people_crossing",
            "direction": direction,
            "track_id": track_id,
            "location": "parque_matinha_entrada_principal"
        }
        
        try:
            # Resiliência: Timeout curto e tratamento básico de erro
            response = requests.post(
                self.config.API_URL, 
                json=payload, 
                headers=self.headers,
                timeout=2.0
            )
            if response.status_code != 200:
                self.logger.warning(f"Erro ao enviar evento: {response.status_code}")
        except Exception as e:
            self.logger.error(f"Falha na conexão com servidor de eventos: {e}")
