# persistencia.py
# Leitura e escrita do histórico de partidas em arquivo JSON.
# Funciona tanto no VS Code (Windows/macOS) quanto empacotado em .exe.

from datetime import datetime
import json
import os
import sys


class GerenciadorHistorico:
    """Salva e carrega o histórico de partidas em um arquivo JSON."""

    def __init__(self, nome_arquivo="historico.json", pasta_base=None):
        self.pasta_dados = self._escolher_pasta_gravavel(pasta_base)
        self.caminho_arquivo = os.path.join(self.pasta_dados, nome_arquivo)

    def _pasta_padrao(self):
        """Retorna a pasta do .exe (se empacotado) ou a pasta deste código."""
        if getattr(sys, "frozen", False):
            return os.path.dirname(sys.executable)
        return os.path.dirname(os.path.abspath(__file__))

    def _pasta_permite_escrita(self, pasta):
        """Testa se o sistema permite criar arquivos na pasta informada."""
        caminho_teste = os.path.join(pasta, ".teste_escrita_snake.tmp")
        try:
            with open(caminho_teste, "w", encoding="utf-8") as arquivo:
                arquivo.write("ok")
            os.remove(caminho_teste)
            return True
        except OSError:
            return False

    def _escolher_pasta_gravavel(self, pasta_base=None):
        """Tenta usar a pasta do programa; se protegida, usa a pasta do usuário."""
        pasta_preferida = pasta_base if pasta_base is not None else self._pasta_padrao()

        try:
            os.makedirs(pasta_preferida, exist_ok=True)
            if self._pasta_permite_escrita(pasta_preferida):
                return pasta_preferida
        except OSError:
            pass

        # Fallback seguro caso o .exe esteja em Program Files ou pasta sem permissão
        pasta_usuario = os.path.join(os.path.expanduser("~"), "snake_ufrj_dados")
        os.makedirs(pasta_usuario, exist_ok=True)
        return pasta_usuario

    def carregar(self):
        """Lê a lista de partidas salvas. Retorna lista vazia se ainda não existir."""
        if not os.path.exists(self.caminho_arquivo):
            return []

        try:
            with open(self.caminho_arquivo, "r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)
                if isinstance(dados, list):
                    return dados
                return []
        except (OSError, json.JSONDecodeError):
            # Se o arquivo estiver corrompido ou ilegível, evita que o jogo quebre
            return []

    def salvar_partida(self, macas, duracao_segundos, linha_do_tempo):
        """Adiciona uma nova partida ao histórico e grava no arquivo JSON."""
        historico = self.carregar()

        registro = {
            "rodada": len(historico) + 1,
            "data_hora": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            "macas": int(macas),
            "duracao_segundos": round(float(duracao_segundos), 2),
            "linha_do_tempo": linha_do_tempo,
        }

        historico.append(registro)

        try:
            with open(self.caminho_arquivo, "w", encoding="utf-8") as arquivo:
                json.dump(historico, arquivo, indent=2, ensure_ascii=False)
        except OSError as erro:
            print("Aviso: não foi possível salvar o histórico:", erro)

        return registro

    def obter_ultimas(self, limite=5):
        """Retorna as últimas N partidas registradas (para exibir no gráfico)."""
        if limite <= 0:
            return []
        historico = self.carregar()
        return historico[-limite:]

    def obter_recorde(self):
        """Retorna a maior quantidade de maçãs comidas em todo o histórico."""
        historico = self.carregar()
        if len(historico) == 0:
            return 0

        maior = 0
        for partida in historico:
            macas = partida.get("macas", 0)
            if macas > maior:
                maior = macas
        return maior

    def obter_pasta_dados(self):
        """Retorna a pasta gravável onde ficam o JSON e gráficos exportados."""
        return self.pasta_dados


# --- TESTE RÁPIDO NO TERMINAL (usa arquivo temporário e limpa ao final) ---
if __name__ == "__main__":
    print("=== Testando persistencia.py ===")
    gerenciador = GerenciadorHistorico(nome_arquivo="teste_historico.json")
    print("Pasta de dados escolhida:", gerenciador.obter_pasta_dados())

    # Simula 2 partidas com linha do tempo [segundos, macas_acumuladas]
    gerenciador.salvar_partida(
        macas=3,
        duracao_segundos=12.5,
        linha_do_tempo=[[0.0, 0], [3.1, 1], [7.4, 2], [11.0, 3], [12.5, 3]],
    )
    gerenciador.salvar_partida(
        macas=5,
        duracao_segundos=18.2,
        linha_do_tempo=[[0.0, 0], [2.5, 1], [6.0, 2], [9.8, 3], [13.2, 4], [16.5, 5], [18.2, 5]],
    )

    ultimas = gerenciador.obter_ultimas(limite=5)
    print("Total de partidas carregadas:", len(ultimas))
    print("Recorde encontrado:", gerenciador.obter_recorde())
    print("Última partida salva:", ultimas[-1])

    # Remove o arquivo de teste para não sujar o histórico real do jogo
    if os.path.exists(gerenciador.caminho_arquivo):
        os.remove(gerenciador.caminho_arquivo)
        print("Arquivo de teste removido com sucesso.")