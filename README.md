# Snake UFRJ — Trabalho Final de Computação 2

Jogo clássico da cobrinha em Python com estética pixel art florestal, lógica desacoplada em matriz 2D, histórico persistente em JSON e gráfico de linhas comparando o ritmo das partidas (maçãs acumuladas × tempo).

## Como executar a partir do código-fonte (macOS / Windows)

1. Baixe ou clone este repositório e abra a pasta do projeto no terminal.
2. Crie e ative um ambiente virtual (opcional, recomendado):
   * **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```
   * **Windows:**
     ```bash
     python -m venv .venv
     .venv\Scripts\activate
     ```
3. Instale as dependências e execute o jogo:
   ```bash
   pip install -r requirements.txt
   python main.py
## Como executar o painel interativo (Streamlit)

Com as dependências instaladas, execute no terminal:
```bash
streamlit run app_streamlit.py
---

## Passo 4: Como testar na prática

1. No terminal, dentro da pasta do projeto, execute:
   ```bash
   streamlit run app_streamlit.py
O jogo desktop (main.py) exige instalar o Pygame separadamente com pip install pygame
