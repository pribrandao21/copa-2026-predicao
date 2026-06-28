import requests
import oracledb

from config import API_KEY, DB_DSN, DB_PASSWORD, DB_USER

HEADERS = {'X-Auth-Token': API_KEY}
URL_COMPETICAO = 'https://api.football-data.org/v4/competitions/WC/teams'

# Dicionário de tradução: Chave (Como a API manda) -> Valor (Como deve estar no seu Oracle)
DICIONARIO_PAISES = {
    'France': 'França',
    'South Africa': 'África do Sul',
    'Algeria': 'Argélia',
    'Australia': 'Austrália',
    'New Zealand': 'Nova Zelândia',
    'Switzerland': 'Suíça',
    'Ecuador': 'Equador',
    'Sweden': 'Suécia',
    'Czechia': 'República Tcheca',  # ou República Checa
    'Croatia': 'Croácia',
    'Saudi Arabia': 'Arábia Saudita',
    'Tunisia': 'Tunísia',
    'Turkey': 'Turquia',
    'Belgium': 'Bélgica',
    'Morocco': 'Marrocos',
    'Colombia': 'Colômbia',
    'Egypt': 'Egito',
    'Canada': 'Canadá',
    'Panama': 'Panamá',
    'Cape Verde Islands': 'Cabo Verde',
    'Ivory Coast': 'Costa do Marfim',
    'Qatar': 'Catar',
    'Jordan': 'Jordânia',
    'Iraq': 'Iraque',
    'Uzbekistan': 'Uzbequistão',
    'Netherlands': 'Holanda',  # ou Países Baixos
    'Norway': 'Noruega',
    'Scotland': 'Escócia',
    'Austria': 'Áustria',
    'Iran': 'Irã',
    'Bosnia-Herzegovina': 'Bósnia e Herzegovina',
    'Congo DR': 'Congo',
    'Uruguay': 'Uruguai',
    'Germany': 'Alemanha',
    'Spain': 'Espanha',
    'Paraguay': 'Paraguai',
    'Ghana': 'Gana',
    'Brazil': 'Brasil',
    'Japan': 'Japão',
    'Mexico': 'México',
    'England': 'Inglaterra',
    'United States': 'Estados Unidos',
    'South Korea': 'Coreia do Sul'
}

def carregar_selecoes_faltantes():
    try:
        print("A buscar seleções da API para o ajuste...")
        response = requests.get(URL_COMPETICAO, headers=HEADERS)
        dados_competicao = response.json()
        
        conn = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
        cursor = conn.cursor()

        for team in dados_competicao['teams']:
            nome_api = team['name']
            team_id = team['id']
            
            # Se o país não estiver no nosso dicionário, usa o nome da API mesmo
            nome_traduzido = DICIONARIO_PAISES.get(nome_api, nome_api)
            
            # Busca no banco usando o nome traduzido em português
            cursor.execute("SELECT id_selecao FROM Selecoes WHERE nome = :nome", [nome_traduzido])
            res = cursor.fetchone()
            
            if res:
                id_selecao_local = res[0]
                
                # Verificar se já existem jogadores para essa seleção no banco (evita duplicar se rodar de novo)
                cursor.execute("SELECT COUNT(*) FROM Jogadores WHERE id_selecao = :1", [id_selecao_local])
                if cursor.fetchone()[0] > 0:
                    print(f"[-] {nome_traduzido} já possui jogadores no banco. Ignorando...")
                    continue
                
                # Busca o elenco na API
                url_team = f'https://api.football-data.org/v4/teams/{team_id}'
                response_team = requests.get(url_team, headers=HEADERS)
                dados_team = response_team.json()
                
                if 'squad' in dados_team and dados_team['squad']:
                    jogadores_inserir = []
                    for jogador in dados_team['squad']:
                        jogadores_inserir.append((id_selecao_local, str(jogador['name']), str(jogador['position'])))
                    
                    cursor.executemany(
                        "INSERT INTO Jogadores (id_selecao, NOME, POSICAO) VALUES (:1, :2, :3)", 
                        jogadores_inserir
                    )
                    conn.commit()
                    print(f"[+] Sucesso! {len(jogadores_inserir)} jogadores inseridos para: {nome_traduzido}")
            else:
                # Se mesmo com o dicionário não achar no Oracle, ele avisa aqui
                print(f"[!] Aviso: '{nome_traduzido}' não existe na tabela Selecoes do banco.")

        cursor.close()
        conn.close()
        print("\nCarga de ajuste finalizada!")

    except Exception as e:
        print(f"Erro: {e}")

if __name__ == "__main__":
    carregar_selecoes_faltantes()