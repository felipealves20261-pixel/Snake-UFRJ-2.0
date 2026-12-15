# app_streamlit.py
# Painel web interativo em Streamlit para acompanhar estatísticas e gráficos do Snake UFRJ.
# Reaproveita diretamente persistencia.py e grafico.py, sem alterar o jogo em Pygame.

import os
import subprocess
import sys
import streamlit as st

from persistencia import GerenciadorHistorico
from grafico import GeradorGrafico

# Configuração básica da página web
st.set_page_config(
    page_title="Snake UFRJ — Painel de Partidas",
    page_icon="🐍",
    layout="wide",
)

st.title("🐍 Snake UFRJ — Dashboard de Desempenho")
st.caption("Trabalho de Computação 2 | Análise de histórico e evolução das partidas")

# Conecta aos módulos já existentes no projeto
historico = GerenciadorHistorico(nome_arquivo="historico.json")
gerador = GeradorGrafico()
partidas = historico.carregar()

# --- BARRA LATERAL (AÇÕES E FILTROS) ---
with st.sidebar:
    st.header("Controles")

    if st.button("🔄 Atualizar dados", use_container_width=True):
        st.rerun()

    # Botão para abrir o jogo Pygame em uma janela separada (execução local)
    if st.button("🎮 Jogar (Abrir Pygame)", use_container_width=True):
        caminho_main = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "main.py"
        )
        subprocess.Popen([sys.executable, caminho_main])
        st.success("Jogo iniciado em outra janela! Ao terminar, clique em 'Atualizar dados'.")

    st.divider()
    st.subheader("Filtro de Rodadas")

# Caso nenhuma partida tenha sido salva ainda
if not partidas:
    st.info(
        "Nenhuma partida encontrada em `historico.json`. "
        "Jogue pelo menos uma rodada clicando em **🎮 Jogar (Abrir Pygame)** "
        "ou rodando `python main.py`, depois clique em **🔄 Atualizar dados**."
    )
    st.stop()

# --- CÁLCULO DAS MÉTRICAS GERAIS ---
total_partidas = len(partidas)
recorde = historico.obter_recorde()
media_macas = sum(p.get("macas", 0) for p in partidas) / total_partidas
media_tempo = sum(p.get("duracao_segundos", 0.0) for p in partidas) / total_partidas

col1, col2, col3, col4 = st.columns(4)
col1.metric("Partidas Jogadas", total_partidas)
col2.metric("Recorde (Maçãs)", recorde)
col3.metric("Média de Maçãs", f"{media_macas:.1f}")
col4.metric("Duração Média", f"{media_tempo:.1f} s")

st.divider()

# --- SELEÇÃO INTERATIVA DE RODADAS PARA O GRÁFICO ---
opcoes_rodadas = [
    f"Rodada {p.get('rodada', i + 1)} ({p.get('macas', 0)} maçãs - {p.get('data_hora', '')})"
    for i, p in enumerate(partidas)
]
mapa_opcoes = dict(zip(opcoes_rodadas, partidas))

# Por padrão, seleciona até as últimas 6 rodadas (mesmo critério do Pygame)
padrao_selecao = opcoes_rodadas[-6:]

with st.sidebar:
    selecionadas = st.multiselect(
        "Escolha quais rodadas comparar no gráfico:",
        options=opcoes_rodadas,
        default=padrao_selecao,
    )

partidas_filtradas = [mapa_opcoes[rotulo] for rotulo in selecionadas]

# --- GRÁFICO DE EVOLUÇÃO (REAPROVEITANDO grafico.py) ---
st.subheader("📈 Evolução das Partidas (Maçãs Acumuladas × Tempo)")

if not partidas_filtradas:
    st.warning("Selecione ao menos uma rodada na barra lateral para gerar o gráfico.")
else:
    caminho_grafico = os.path.join(
        historico.obter_pasta_dados(), "grafico_streamlit.png"
    )
    gerou = gerador.gerar_grafico_linhas(
        partidas_filtradas,
        caminho_grafico,
        largura_px=900,
        altura_px=450,
    )

    if gerou and os.path.exists(caminho_grafico):
        st.image(caminho_grafico)

        with open(caminho_grafico, "rb") as arquivo_img:
            st.download_button(
                label="⬇️ Baixar gráfico em PNG",
                data=arquivo_img,
                file_name="evolucao_snake_ufrj.png",
                mime="image/png",
            )
    else:
        st.error("Não foi possível gerar o gráfico.")

st.divider()

# --- TABELA DO HISTÓRICO COMPLETO ---
st.subheader("📋 Histórico Completo de Partidas")

tabela_formatada = []
for i, p in enumerate(reversed(partidas)):
    macas = p.get("macas", 0)
    duracao = p.get("duracao_segundos", 0.0)
    ritmo = (macas / duracao * 60) if duracao > 0 else 0.0

    tabela_formatada.append({
        "Rodada": p.get("rodada", len(partidas) - i),
        "Data e Hora": p.get("data_hora", "-"),
        "Maçãs": macas,
        "Duração (s)": duracao,
        "Ritmo (maçãs/min)": round(ritmo, 1),
    })

st.dataframe(tabela_formatada, use_container_width=True, hide_index=True)