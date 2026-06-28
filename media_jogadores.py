import oracledb

from config import DB_DSN, DB_PASSWORD, DB_USER

def calcular_media_jogadores():
    try:
        # Conexão com o Oracle
        conn = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
        cursor = conn.cursor()

        # 1. Puxar as estatísticas brutas dos jogadores
        # (Em um cenário real, esses números viriam agregados da API de estatísticas)
        cursor.execute("SELECT id_jogador, gols, assistencias, minutos_jogados, partidas_jogadas FROM Estatisticas_Jogadores")
        registros = cursor.fetchall()

        if not registros:
            print("[!] Nenhuma estatística encontrada para calcular. Insira dados de teste primeiro.")
            return

        for reg in registros:
            id_jogador, gols, assistencias, minutos, partidas = reg
            
            # Se o jogador não entrou em campo, a média é zero
            if partidas == 0 or minutos == 0:
                media = 0.0
            else:
                # FÓRMULA DE MÉDIA DA COPA (Sistemas de Informação):
                # Peso 3 para Gols, Peso 2 para Assistências, Peso 1 para Tempo em Campo por jogo
                peso_gols = gols * 3.0
                peso_assists = assistencias * 2.0
                fator_minutos = (minutos / partidas) / 90.0  # Proporção de jogos completos
                
                media = (peso_gols + peso_assists + fator_minutos) / 3.0
                # Limita a nota máxima em 10.0
                media = min(round(media, 2), 10.0)

            # 2. Atualiza a média calculada diretamente na tabela do Oracle
            cursor.execute(
                """
                UPDATE Estatisticas_Jogadores 
                SET media_calculada = :1 
                WHERE id_jogador = :2
                """,
                [media, id_jogador]
            )
            print(f"[+] ID Jogador: {id_jogador} | Nova Média Calculada: {media}")

        conn.commit()
        print("\n[✓] Todas as médias foram atualizadas com sucesso no Oracle!")
        
        cursor.close()
        conn.close()

    except Exception as e:
        print(f"Erro no processamento da média: {e}")

if __name__ == "__main__":
    calcular_media_jogadores()