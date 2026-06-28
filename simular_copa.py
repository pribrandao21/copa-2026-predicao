import oracledb
import random

from config import DB_DSN, DB_PASSWORD, DB_USER

def buscar_forca_selecao(cursor, id_selecao):
    query = """
        SELECT SUM(e.media_calculada) 
        FROM Jogadores j
        JOIN Estatisticas_Jogadores e ON j.id_jogador = e.id_jogador
        WHERE j.id_selecao = :1
    """
    cursor.execute(query, [id_selecao])
    res = cursor.fetchone()
    return float(res[0]) if res and res[0] else 50.0

def simular_e_gravar_previsoes():
    try:
        conn = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
        cursor = conn.cursor()

        # Puxa os confrontos incluindo o placar real (gols_mandante/visitante) vindo da API
        query_confrontos = """
            SELECT c.id_confronto, c.id_mandante, c.id_visitante, 
                   s1.nome as nome_mandante, s2.nome as nome_visitante, c.fase,
                   c.gols_mandante, c.gols_visitante, c.status
            FROM Confrontos c
            JOIN Selecoes s1 ON c.id_mandante = s1.id_selecao
            JOIN Selecoes s2 ON c.id_visitante = s2.id_selecao
            ORDER BY c.data_jogo ASC
        """
        cursor.execute(query_confrontos)
        confrontos = cursor.fetchall()

        print("=== COMPARATIVO: PREVISÃO DO MODELO VS RESULTADO REAL ===\n")

        for jogo in confrontos:
            id_conf, id_mandante, id_visitante, nome_m, nome_v, fase, real_m, real_v, status = jogo
            
            # 1. Calcula a força do elenco
            forca_m = buscar_forca_selecao(cursor, id_mandante)
            forca_v = buscar_forca_selecao(cursor, id_visitante)

            # 2. Lógica de probabilidade ponderada
            peso_mandante = forca_m + 20
            peso_visitante = forca_v + 20
            peso_empate = (forca_m + forca_v) / 4.0

            resultado_sorteio = random.choices(['MANDANTE', 'EMPATE', 'VISITANTE'], weights=[peso_mandante, peso_empate, peso_visitante], k=1)[0]

            # 3. Gera o placar previsto pelo modelo
            if resultado_sorteio == 'MANDANTE':
                prev_m = random.randint(1, 4)
                prev_v = random.randint(0, prev_m - 1)
            elif resultado_sorteio == 'VISITANTE':
                prev_v = random.randint(1, 4)
                prev_m = random.randint(0, prev_v - 1)
            else:
                prev_m = random.randint(0, 2)
                prev_v = prev_m

            # 4. Grava a previsão do modelo no banco de dados para consultas futuras
            cursor.execute(
                """
                UPDATE Confrontos 
                SET gols_previstos_mandante = :1, gols_previstos_visitante = :2
                WHERE id_confronto = :3
                """,
                [prev_m, prev_v, id_conf]
            )

            # 5. Formata a exibição do Placar Real (se o jogo já aconteceu ou não)
            placar_real = f"{real_m} x {real_v}" if status == "FINISHED" or real_m is not None else "Não aconteceu"

            print(f"[{fase}] {nome_m} x {nome_v}")
            print(f"   -> 🔮 Previsto: {prev_m} x {prev_v}")
            print(f"   -> ⚽ Real (API): {placar_real}")
            print("-" * 50)

            print(f"[{fase}] {nome_m} x {nome_v} -> 🔮 Previsto: {prev_m} x {prev_v}")

        conn.commit()
        cursor.close()
        conn.close()
        print("\n=== SIMULAÇÃO E GRAVAÇÃO CONCLUÍDAS ===")

    except Exception as e:
        print(f"[!] Erro: {e}")

if __name__ == "__main__":
    simular_e_gravar_previsoes()

