import oracledb
import random

from config import DB_DSN, DB_PASSWORD, DB_USER

def gerar_massa_scouts():
    try:
        conn = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
        cursor = conn.cursor()

        # 1. Buscar todos os jogadores inseridos pela API
        cursor.execute("SELECT id_jogador, posicao FROM Jogadores")
        jogadores = cursor.fetchall() # traz todos os dados da tabela Jogadores

        if not jogadores:
            print("[!] Nenhum jogador encontrado no banco. Rode o teste1.py primeiro.")
            return

        print(f"Gerando estatísticas de desempenho para {len(jogadores)} jogadores...")

        # Limpar dados antigos de teste para não duplicar chave estrangeira
        cursor.execute("TRUNCATE TABLE Estatisticas_Jogadores")

        estatisticas_lote = []

        for jogador in jogadores:
            id_jogador, posicao = jogador
            
            # Simular partidas jogadas na temporada (entre 5 e 15 jogos)
            partidas = random.randint(5, 15)
            minutos = partidas * random.randint(25, 90) # média de minutos por jogo
            
            gols = 0
            assistencias = 0

            # Lógica proporcional à posição do atleta
            if posicao in ['Offence', 'Attacker']:
                gols = random.choices([0, 1, 2, 3, 5, 8], weights=[20, 30, 25, 15, 7, 3])[0]
                assistencias = random.randint(0, 4)
            elif posicao == 'Midfield':
                gols = random.randint(0, 2)
                assistencias = random.choices([0, 1, 2, 3, 5], weights=[25, 35, 20, 15, 5])[0]
            elif posicao == 'Defence':
                gols = random.choices([0, 1], weights=[90, 10])[0]
                assistencias = random.randint(0, 1)
            elif posicao == 'Goalkeeper':
                gols = 0
                assistencias = 0
                minutos = partidas * 90 # Goleiro raramente é substituído

            estatisticas_lote.append((id_jogador, gols, assistencias, minutos, partidas))

        # 2. Inserção em lote para alta performance no Oracle
        cursor.executemany(
            """
            INSERT INTO Estatisticas_Jogadores (id_jogador, gols, assistencias, minutos_jogados, partidas_jogadas)
            VALUES (:1, :2, :3, :4, :5)
            """,
            estatisticas_lote
        )

        conn.commit()
        print(f"[✓] {len(estatisticas_lote)} registros de performance criados com sucesso!")

        cursor.close()
        conn.close()

    except Exception as e:
        print(f"[!] Erro ao gerar dados de scouts: {e}")

if __name__ == "__main__":
    gerar_massa_scouts()