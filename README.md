🌦️ Weather ETL Pipeline — Dados Reais de Clima via API

Projeto completo de Coleta, Transformação e Carga (ETL) para um Data Lake + Banco Analítico


---

📌 Visão Geral

Este projeto implementa um pipeline ETL completo que coleta dados reais da API Open-Meteo, transforma e organiza em tabelas analíticas, e finalmente armazena tudo em um SQLite (podendo ser migrado para PostgreSQL/MySQL facilmente).

É um projeto ideal para demonstrar habilidades sólidas em:

✔ Engenharia de Dados
✔ Processos ETL
✔ Consumo de APIs
✔ Limpeza e Transformação de Dados
✔ Criação de Data Lake e Data Warehouse
✔ Python + Pandas
✔ SQL para análise


---

🔧 Tecnologias Utilizadas

Componente	Tecnologia

Linguagem	Python 3
API Clima	Open-Meteo
Biblioteca HTTP	requests
Processamento	pandas
Banco de dados	SQLite (pode trocar para PostgreSQL)
Automação ETL	Python script
Ferramenta analítica	Power BI / SQL



---

🏗️ Arquitetura do Projeto

┌──────────────────┐
            │     API Pública   │
            │    Open-Meteo     │
            └─────────┬────────┘
                      │
                      ▼
             Raw Layer (CSV)
         raw_weather_{date}.csv
                      │
                      ▼
         Processing & Cleaning Layer
            Tratamento de nulos,
        normalização, renomeação, tipos
                      │
                      ▼
         Curated Layer (Data Warehouse)
                weather_daily
                      │
                      ▼
              Banco SQLite (DW)


---

🧪 Como Funciona o ETL

1. Extração (E)

O script consome dados reais da API:

Temperatura máxima e mínima

Umidade

Precipitação

Velocidade do vento

Data


2. Transformação (T)

Converte tipos de dados

Cria colunas calculadas (ex: amplitude térmica)

Organiza por data

Remove valores inconsistentes

Padroniza colunas


3. Carga (L)

Salva CSV (Raw e Curated)

Cria e popula tabela weather_daily no SQLite



---

📂 Estrutura do Repositório

weather-etl/
│── data/
│   ├── raw_weather.csv
│   ├── weather_clean.csv
│   └── weather_daily.csv
│── src/
│   └── etl_weather.py
│── sql/
│   └── weather_ddl.sql
│── powerbi/
│   └── weather_dashboard.pbix (opcional)
│── requirements.txt
│── README.md


---

▶️ Como Executar o Projeto

1. Instalar dependências

pip install -r requirements.txt

2. Rodar o pipeline ETL

python src/etl_weather.py

3. Abrir o banco

Use DBeaver, DB Browser ou SQLiteStudio para abrir:

weather_dw.db


