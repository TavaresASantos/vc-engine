# VC-Engine: Sistema de Contagem Parque da Matinha

Este projeto é um sistema de visão computacional modular projetado para monitorar e contar o fluxo de pessoas (Entrada/Saída) em pontos de acesso do Parque da Matinha.

## 🚀 Tecnologias
- **Python 3.10+**
- **OpenCV**: Processamento de vídeo.
- **Ultralytics YOLOv8**: Detecção e Rastreamento (Tracking) de objetos.
- **Requests**: Integração com API de eventos.

## 📦 Instalação

1. **Clone o repositório:**
   ```bash
   git clone <url-do-repositorio>
   cd vc-engine
   ```

2. **Crie e ative um ambiente virtual:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # Linux/macOS
   # ou
   .venv\Scripts\activate     # Windows
   ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

## ⚙️ Configuração

Crie um arquivo `.env` na raiz do projeto (um exemplo já foi criado durante o setup):
```env
JWT_TOKEN=seu_token_jwt_aqui
API_URL=http://localhost:3000/events
LINE_Y=0.5  # Posição da linha (0.0 a 1.0 da altura do frame)
```

## 🛠️ Uso

O script aceita fontes de vídeo locais ou fluxos RTSP.

### Modo de Teste (PoC)
Para rodar em um arquivo de vídeo com interface visual:
```bash
python main.py --source media/1.mp4 --debug
```

### Modo Produção
Para rodar em uma câmera IP via RTSP (sem interface visual para economizar recursos):
```bash
python main.py --source rtsp://usuario:senha@ip_da_camera:554/stream
```

## 📊 Arquitetura
O sistema é dividido em três módulos principais:
1. **Config (`app/config.py`)**: Centraliza variáveis de ambiente e gerencia a comunicação HTTP resiliente.
2. **Tracker (`app/vision/tracker.py`)**: Implementa a lógica de detecção com YOLOv8 e o algoritmo de rastreamento BoT-SORT.
3. **Main (`main.py`)**: Orquestrador que gerencia o ciclo de vida da captura e exibe métricas de performance (FPS).

## 🛡️ Segurança
Os eventos são disparados via POST HTTP com autenticação Bearer JWT. O sistema é resiliente a falhas de rede, registrando avisos no console sem interromper o processamento da visão.
