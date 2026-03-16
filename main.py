import cv2
import argparse
import time
import sys
from app.config import Config, EventNotifier
from app.vision.tracker import PeopleCounter

def main():
    parser = argparse.ArgumentParser(description="Sistema de Contagem - Parque da Matinha")
    parser.add_argument("--source", type=str, required=True, help="Caminho do vídeo ou URL RTSP")
    parser.add_argument("--debug", action="store_true", help="Habilitar visualização OpenCV")
    args = parser.parse_args()

    # Inicialização de componentes
    config = Config()
    notifier = EventNotifier(config)
    counter = PeopleCounter(config, notifier)

    # Captura de vídeo
    cap = cv2.VideoCapture(args.source)
    if not cap.isOpened():
        print(f"Erro: Não foi possível abrir a fonte de vídeo: {args.source}")
        sys.exit(1)

    print(f"Processando: {args.source}")
    print("Pressione 'q' para sair.")

    # Variáveis para cálculo de FPS
    start_time = time.time()
    frame_count = 0

    try:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                # Se for arquivo, termina. Se for RTSP, poderia tentar reconectar.
                break

            frame_count += 1
            
            # Processamento
            processed_frame, in_c, out_c = counter.process_frame(frame, debug=args.debug)

            # Cálculo de FPS (janela móvel ou média simples)
            elapsed_time = time.time() - start_time
            avg_fps = frame_count / elapsed_time

            if args.debug:
                # Info na tela
                cv2.putText(processed_frame, f"FPS: {avg_fps:.1f}", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                cv2.putText(processed_frame, f"IN: {in_c} OUT: {out_c}", (10, 70),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)
                
                cv2.imshow("Matinha Vision System - Debug Mode", processed_frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            
            # Print de progresso a cada 30 frames
            if frame_count % 30 == 0:
                print(f"Status: {frame_count} frames | Avg FPS: {avg_fps:.2f} | IN: {in_c} | OUT: {out_c}", end="\r")

    except KeyboardInterrupt:
        print("\nInterrompido pelo usuário.")
    finally:
        total_time = time.time() - start_time
        print(f"\n--- Relatório Final ---")
        print(f"Total de Frames: {frame_count}")
        print(f"Tempo Total: {total_time:.2f}s")
        print(f"FPS Médio Final: {frame_count / total_time:.2f}")
        print(f"Total Entrada: {counter.in_count}")
        print(f"Total Saída: {counter.out_count}")
        
        cap.release()
        if args.debug:
            cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
