import requests
import oracledb
from datetime import datetime

from config import API_KEY, DB_DSN, DB_PASSWORD, DB_USER

HEADERS = {'X-Auth-Token': API_KEY}
URL_MATCHES = 'https://api.football-data.org/v4/competitions/WC/matches'

# Reaproveitando o seu dicionário de tradução campeão
DICIONARIO_PAISES = {
    'Uruguay': 'Uruguai', 'Germany': 'Alemanha', 'Spain': 'Espanha', 'Paraguay': 'Paraguai',
    'Argentina': 'Argentina', 'Ghana': 'Gana', 'Brazil': 'Brasil', 'Portugal': 'Portugal',
    'Japan': 'Japão', 'Mexico': 'México', 'England': 'Inglaterra', 'United States': 'Estados Unidos',
    'South Korea': 'Coreia do Sul', 'France': 'França', 'South Africa': 'África do Sul',
    'Algeria': 'Argélia', 'Australia': 'Austrália', 'New Zealand': 'Nova Zelândia',
    'Switzerland': 'Suíça', 'Ecuador': 'Equador', 'Sweden': 'Suécia', 'Czechia': 'República Tcheca',
    'Croatia': 'Croácia', 'Saudi Arabia': 'Arábia Saudita', 'Tunisia': 'Tunísia', 'Turkey': 'Turquia',
    'Senegal': 'Senegal', 'Belgium': 'Bélgica', 'Morocco': 'Marrocos', 'Austria': 'Áustria',
    'Colombia': 'Colômbia', 'Egypt': 'Egito', 'Canada': 'Canadá', 'Haiti': 'Haiti', 'Iran': 'Irã',
    'Bosnia-Herzegovina': 'Bósnia e Herzegovina', 'Panama': 'Panamá', 'Cape Verde Islands': 'Cabo Verde',
    'Congo DR': 'Congo', 'Ivory Coast': 'Costa do Marfim', 'Qatar': 'Catar', 'Jordan': 'Jordânia',
    'Iraq': 'Iraque', 'Uzbekistan': 'Uzbequistão', 'Netherlands': 'Holanda', 'Norway': 'Noruega',
    'Scotland': 'Escócia', 'Curaçao': 'Curaçao'
}

def buscar_id_selecao(cursor, nome_api):
    nome_traduzido = DICIONARIO_PAISES.get(nome_api, nome_api)
    cursor.execute("SELECT id_selecao FROM Selecoes WHERE nome = :nome", [nome_traduzido])
    res = cursor.fetchone()
    return res[0] if res else None

def carregar_partidas():
    try:
        print("A buscar partidas da Copa do Mundo na API...")
        response = requests.get(URL_MATCHES, headers=HEADERS)
        dados = response.json()

        if 'matches' not in dados:
            print("[!] Erro ao obter partidas. Verifique sua API Key.")
            return

        conn = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
        cursor = conn.cursor()

        jogos_inseridos = 0
        jogos_atualizados = 0

        for match in dados['matches']:
            id_api = match['id']
            status = match['status']
            fase = match['stage']
            
            # Tratar a data (ex: 2026-06-12T20:00:00Z)
            data_str = match['utcDate'].replace('T', ' ').replace('Z', '')
            data_jogo = datetime.strptime(data_str, '%Y-%m-%d %H:%M:%S')

            # Pegar os nomes puros da API
            nome_mandante_api = match['homeTeam']['name']
            nome_visitante_api = match['awayTeam']['name']

            # Descobrir os IDs correspondentes no seu Oracle
            id_mandante = buscar_id_selecao(cursor, nome_mandante_api)
            id_visitante = buscar_id_selecao(cursor, nome_visitante_api)

            # Se alguma das seleções do confronto não estiver no seu banco, pula
            if not id_mandante or not id_visitante:
                continue

            # Pegar os placares (se o jogo não aconteceu, vem None da API)
            gols_mandante = match['score']['fullTime']['home']
            gols_visitante = match['score']['fullTime']['away']

            # Verificar se o confronto já existe na tabela pelo ID da API
            cursor.execute("SELECT id_confronto, status FROM Confrontos WHERE id_api_match = :1", [id_api])
            check = cursor.fetchone()

            if not check:
                # Inserir novo confronto
                cursor.execute(
                    """
                    INSERT INTO Confrontos (id_api_match, id_mandante, id_visitante, gols_mandante, gols_visitante, data_jogo, status, fase)
                    VALUES (:1, :2, :3, :4, :5, :6, :7, :8)
                    """,
                    [id_api, id_mandante, id_visitante, gols_mandante, gols_visitante, data_jogo, status, fase]
                )
                jogos_inseridos += 1
            else:
                id_confronto_local, status_local = check
                # Se o jogo mudou de status (ex: era SCHEDULED e virou FINISHED), atualiza o placar
                if status_local != status:
                    cursor.execute(
                        """
                        UPDATE Confrontos 
                        SET gols_mandante = :1, gols_visitante = :2, status = :3 
                        WHERE id_confronto = :4
                        """,
                        [gols_mandante, gols_visitante, status, id_confronto_local]
                    )
                    jogos_atualizados += 1

        conn.commit()
        cursor.close()
        conn.close()

        print(f"\n[✓] Sincronização Concluída!")
        print(f"[+] Novos confrontos cadastrados: {jogos_inseridos}")
        print(f"[*] Confrontos atualizados/atualizados: {jogos_atualizados}")

    except Exception as e:
        print(f"[!] Erro no processamento: {e}")

if __name__ == "__main__":
    carregar_partidas()

