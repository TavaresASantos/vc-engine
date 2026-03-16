import cv2
import numpy as np
from ultralytics import YOLO
from typing import List, Dict, Tuple
from app.config import Config, EventNotifier

class PeopleCounter:
    def __init__(self, config: Config, notifier: EventNotifier):
        self.config = config
        self.model = YOLO(config.MODEL_PATH)
        self.notifier = notifier
        
        # Estado do rastreamento (Track ID -> última posição Y)
        self.track_history: Dict[int, float] = {}
        # IDs que já cruzaram para evitar contagem múltipla enquanto o ID for mantido
        self.counted_ids = set()
        
        # Contadores locais para estatísticas de console
        self.in_count = 0
        self.out_count = 0

    def process_frame(self, frame: np.ndarray, debug: bool = False):
        # Rastreamento com YOLO nano
        results = self.model.track(
            frame, 
            persist=True, 
            conf=self.config.CONFIDENCE,
            tracker=self.config.TRACKER,
            classes=[0],  # Apenas classe 'person' no COCO
            verbose=False
        )

        h, w, _ = frame.shape
        line_y = int(self.config.LINE_POSITION * h)

        if debug:
            # Desenha a linha de contagem
            cv2.line(frame, (0, line_y), (w, line_y), (0, 255, 255), 2)
            cv2.putText(frame, "CONTADOR VIRTUAL", (10, line_y - 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

        if results[0].boxes.id is not None:
            boxes = results[0].boxes.xyxy.cpu().numpy().astype(int)
            ids = results[0].boxes.id.cpu().numpy().astype(int)

            for box, track_id in zip(boxes, ids):
                # Ponto de referência: Centro inferior da bounding box
                cx = (box[0] + box[2]) // 2
                cy = box[3]

                prev_y = self.track_history.get(track_id)
                self.track_history[track_id] = cy

                if debug:
                    # Visualização para debug
                    cv2.rectangle(frame, (box[0], box[1]), (box[2], box[3]), (0, 255, 0), 2)
                    cv2.putText(frame, f"ID: {track_id}", (box[0], box[1] - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                    cv2.circle(frame, (cx, cy), 4, (0, 0, 255), -1)

                # Lógica de Cruzamento de Linha
                if prev_y is not None and track_id not in self.counted_ids:
                    # De cima para baixo (ENTRADA)
                    if prev_y < line_y and cy >= line_y:
                        self.in_count += 1
                        self.counted_ids.add(track_id)
                        self.notifier.send_event(track_id, "ENTRADA")
                        print(f"[EVENTO] ID {track_id} ENTROU. Total: {self.in_count}")

                    # De baixo para cima (SAÍDA)
                    elif prev_y > line_y and cy <= line_y:
                        self.out_count += 1
                        self.counted_ids.add(track_id)
                        self.notifier.send_event(track_id, "SAÍDA")
                        print(f"[EVENTO] ID {track_id} SAIU. Total: {self.out_count}")

        # Limpeza de histórico para IDs perdidos (opcional, simplificado aqui)
        if len(self.track_history) > 100:
            self.track_history = {k: v for k, v in self.track_history.items() if k in ids}

        return frame, self.in_count, self.out_count
