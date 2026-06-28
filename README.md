# ⚽ Pipeline de Dados da Copa do Mundo 2026

<img width="1795" height="956" alt="Captura de tela de 2026-06-27 23-40-54" src="https://github.com/user-attachments/assets/484c8281-6219-451f-929b-1f6445d1bea1" />

Projeto desenvolvido para aplicar conceitos de **Sistemas de Informação** e **Business Intelligence**, construindo um pipeline ETL completo que une consumo de APIs esportivas, banco de dados relacional e análise preditiva.

## 💻 Sobre o Projeto
O sistema simula e prevê os confrontos da Copa do Mundo de 2026 baseando-se no scout real e no desempenho individual de cada atleta (Gols, Assistências e Minutos Jogados). O pipeline processa esses dados para calcular a "Força de Elenco" de cada seleção e testa a assertividade do modelo contra os resultados reais dos jogos.

### 🛠️ Stack Tecnológica
* **Linguagem:** Python 3
* **Extração de Dados:** Consumo de API REST utilizando a biblioteca requests do Python.
* **Banco de Dados:** Oracle DB XE (via Docker)
* **Conector Nativo:** `oracledb`
* **Manipulação de Dados:** `Pandas`
* **Visualização Web:** `Streamlit`

## ⚙️ Arquitetura do Pipeline (ETL)
1. **Extract (Extração - `gerar_scouts.py`):** Integração com API esportiva para buscar os dados de minutagem e participação direta (gols/assistências) dos atletas.
2. **Transform (Transformação - `media_jogadores.py`):** Motor de regras em Python que aplica pesos matemáticos ao scout para gerar notas de 0 a 10 para cada jogador.
3. **Load (Carga - Oracle):** Armazenamento estruturado e criação de Views (`VW_ANALISE_PREDICAO`) para cruzar placares previstos com placares reais.
4. **Visualização (`app_copa.py`):** Dashboard interativo gerando KPIs de assertividade, ranking de força das seleções e histórico em tempo real.

---
*Desenvolvido por Priscilla Brandão*
