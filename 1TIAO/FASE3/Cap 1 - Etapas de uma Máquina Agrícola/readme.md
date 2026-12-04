
# FarmTech Solutions — Fase 3

## Cap 1 - Etapas de uma Máquina Agrícola

## 1. Sobre o projeto

Este projeto representa a continuidade da solução de automação agrícola desenvolvida na Fase 2 da FarmTech Solutions.

A solução original utiliza um ESP32 para monitorar variáveis agrícolas e controlar automaticamente um sistema de irrigação.

Na Fase 3, foram acrescentados recursos de armazenamento, tratamento, análise e visualização dos dados coletados, além da integração com um banco de dados Oracle.

## 2. Objetivos

- Monitorar as condições agrícolas utilizando sensores simulados.
- Exportar as leituras do ESP32 em formato CSV.
- Gerar um histórico de três meses de monitoramento.
- Realizar o tratamento dos dados com Python.
- Calcular indicadores de irrigação.
- Analisar estatisticamente as variáveis monitoradas.
- Armazenar os dados em um banco Oracle.
- Disponibilizar consultas SQL para auxiliar na gestão agrícola.

## 3. Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| ESP32 | Monitoramento e controle |
| C++ | Programação embarcada |
| PlatformIO | Desenvolvimento do firmware |
| Wokwi | Simulação do circuito |
| Python | Processamento e integração |
| Pandas | Manipulação dos dados |
| NumPy | Simulação e operações numéricas |
| Matplotlib | Visualização de dados |
| Seaborn | Análise estatística visual |
| Oracle Database | Armazenamento relacional |
| Python-oracledb | Integração com Oracle |
| Python-dotenv | Configuração das credenciais |

## 4. Arquitetura da solução

O projeto mantém a estrutura embarcada da Fase 2 e acrescenta uma camada de processamento e armazenamento de dados.

```mermaid
flowchart TD
    A[Sensores simulados] --> B[ESP32]
    B --> C[Controle de irrigação]
    B --> D[Monitor Serial CSV]
    D --> E[Leituras Wokwi]
    F[Simulação histórica Python] --> G[CSV histórico]
    G --> H[Tratamento Pandas e NumPy]
    H --> I[Indicadores]
    H --> J[Gráficos e correlação]
    H --> K[CSV tratado]
    K --> L[Oracle Database]
    L --> M[Consultas SQL]
```

## 5. Monitoramento com ESP32

O ESP32 realiza a leitura das variáveis agrícolas e controla o acionamento da bomba de irrigação.

As variáveis monitoradas são:

- Temperatura.
- Umidade.
- pH.
- Nitrogênio.
- Fósforo.
- Potássio.
- Probabilidade de chuva.
- Estado da bomba.
- Duração da irrigação.

### 5.1. Lógica de irrigação

A bomba é acionada quando:

- A umidade está abaixo de 50%; ou
- A temperatura está acima de 35 °C e a umidade está abaixo de 70%.

Em ambos os casos, a probabilidade de chuva deve ser inferior a 60%.

Cada acionamento possui duração de dois segundos, conforme a lógica da simulação embarcada.

### 5.2. Exportação das leituras

O firmware foi adaptado para disponibilizar as leituras em formato CSV pelo Monitor Serial, com intervalo de cinco segundos.

Exemplo de saída:

```csv
data_hora,temperatura,umidade,ph,nitrogenio,fosforo,potassio,prob_chuva,estado_bomba,duracao_bomba_segundos
2026-11-12 00:00:05,34.10,40.50,7.00,0,0,0,30,1,2
2026-11-12 00:00:10,34.10,40.50,7.00,0,2,2,30,1,2
2026-11-12 00:00:25,21.40,54.00,7.00,0,2,2,30,0,0
```

Os nutrientes são representados por níveis categóricos:

| Valor | Nível |
|---|---|
| 0 | Não selecionado |
| 1 | Baixo |
| 2 | Médio |
| 3 | Alto |

Esses valores representam categorias simuladas, e não concentrações químicas reais.

## 6. Geração do histórico de dados

Para possibilitar a análise de um período maior de monitoramento, foi desenvolvido o script `scripts/gerar_dados.py`.

O script gera dados sintéticos utilizando a mesma estrutura CSV e os mesmos critérios de irrigação do ESP32.

### Configuração da simulação

| Parâmetro | Valor |
|---|---|
| Data inicial | 01/08/2026 |
| Data final | 31/10/2026 |
| Período | 92 dias |
| Frequência | Uma leitura a cada 4 horas |
| Leituras diárias | 6 |
| Total de registros | 552 |
| Probabilidade de chuva | 30% |
| Duração por acionamento | 2 segundos |
| Origem | Simulação Python |

Foi utilizada uma semente aleatória fixa para garantir a reprodução dos dados.

O histórico sintético não representa medições reais de campo nem uma coleta contínua de três meses pelo ESP32.

## 7. Dicionário de dados

| Variável | Descrição | Unidade |
|---|---|---|
| data_hora | Data e horário da leitura | Timestamp |
| temperatura | Temperatura simulada | °C |
| umidade | Umidade simulada | % |
| ph | pH simulado | 0 a 14 |
| nitrogenio | Nível de nitrogênio | 0 a 3 |
| fosforo | Nível de fósforo | 0 a 3 |
| potassio | Nível de potássio | 0 a 3 |
| prob_chuva | Probabilidade de chuva | % |
| estado_bomba | Acionamento no ciclo | 0 ou 1 |
| duracao_bomba_segundos | Tempo de irrigação | Segundos |
| media_movel_umidade | Média móvel da umidade | % |
| media_movel_ph | Média móvel do pH | pH |
| volume_agua_litros | Volume estimado de água | Litros |
| origem_dado | Identificação da origem | Texto |

## 8. Tratamento e análise dos dados

O script `scripts/analisar_dados.py` realiza o processamento utilizando Pandas e NumPy.

As etapas implementadas são:

- Conversão dos tipos de dados.
- Tratamento de valores ausentes.
- Remoção de registros duplicados.
- Validação das faixas dos sensores.
- Validação da duração dos acionamentos.
- Ordenação cronológica.
- Cálculo de médias móveis.
- Cálculo de indicadores gerais e diários.
- Análise de correlação.
- Exportação dos dados tratados.

### 8.1. Médias móveis

Foi utilizada uma janela de seis registros, equivalente a um dia de leituras na frequência de simulação adotada.

As médias móveis permitem suavizar as variações das leituras de umidade e pH.

### 8.2. Indicadores de irrigação

Foram calculados os seguintes indicadores:

- Quantidade de registros válidos.
- Temperatura média.
- Umidade média, mínima e máxima.
- pH médio, mínimo e máximo.
- Quantidade de acionamentos da bomba.
- Tempo total de irrigação.
- Tempo diário de irrigação.
- Consumo estimado de água.

Para estimar o consumo de água, foi considerada uma vazão hipotética de 8 litros por minuto.

A fórmula utilizada foi:

Volume (L) = Tempo de irrigação (s) / 60 × Vazão (L/min)

A vazão é uma premissa acadêmica, não uma medição física da bomba.

## 9. Visualização dos dados

### 9.1. Evolução temporal da umidade e do pH

O gráfico apresenta as leituras ao longo do período monitorado e suas respectivas médias móveis.

![Séries temporais](graficos/01_series_temporais.png)

### 9.2. Relação entre temperatura, umidade e irrigação

O gráfico permite identificar as condições associadas ao acionamento da bomba.

![Acionamento da bomba](graficos/02_acionamento_bomba.png)

### 9.3. Distribuição dos sensores

Apresenta a distribuição estatística das leituras de temperatura, umidade e pH.

![Distribuição dos sensores](graficos/03_distribuicao_sensores.png)

### 9.4. Matriz de correlação

A matriz permite analisar as relações lineares entre as variáveis monitoradas, incluindo os nutrientes e o acionamento da bomba.

![Matriz de correlação](graficos/04_matriz_correlacao.png)

A interpretação das correlações deve considerar que os dados são sintéticos e foram gerados seguindo regras previamente definidas.

## 10. Banco de dados Oracle

Foi desenvolvido um modelo relacional composto por três tabelas.

| Tabela | Finalidade |
|---|---|
| FT3_CULTURAS | Cadastro das culturas e parâmetros de manejo |
| FT3_LEITURAS | Armazenamento das leituras dos sensores |
| FT3_IRRIGACAO | Registro dos eventos de irrigação |

### 10.1. Modelo entidade-relacionamento

```mermaid
erDiagram
    FT3_CULTURAS ||--o{ FT3_LEITURAS : possui
    FT3_LEITURAS ||--o| FT3_IRRIGACAO : gera

    FT3_CULTURAS {
        NUMBER ID_CULTURA PK
        VARCHAR NOME_CULTURA
        NUMBER UMIDADE_MIN
        NUMBER UMIDADE_MAX
        NUMBER PH_MIN
        NUMBER PH_MAX
    }

    FT3_LEITURAS {
        NUMBER ID_LEITURA PK
        NUMBER ID_CULTURA FK
        TIMESTAMP DATA_HORA
        NUMBER TEMPERATURA
        NUMBER UMIDADE
        NUMBER PH
        NUMBER NITROGENIO
        NUMBER FOSFORO
        NUMBER POTASSIO
        NUMBER PROB_CHUVA
        NUMBER ESTADO_BOMBA
        VARCHAR ORIGEM_DADO
    }

    FT3_IRRIGACAO {
        NUMBER ID_IRRIGACAO PK
        NUMBER ID_LEITURA FK
        NUMBER DURACAO_SEGUNDOS
        NUMBER VOLUME_LITROS
    }
```

### 10.2. Integração Python e Oracle

O script `scripts/carga_oracle.py` realiza:

- Conexão com o banco Oracle.
- Cadastro da cultura agrícola.
- Importação das leituras tratadas.
- Cadastro dos eventos de irrigação.
- Confirmação das transações.
- Tratamento de erros.

A importação utiliza operações em lote com `executemany()`.

A prevenção de duplicidades foi implementada utilizando restrições UNIQUE e operações MERGE.

A cultura cadastrada é a cana-de-açúcar, com parâmetros de manejo ilustrativos para a simulação acadêmica.

## 11. Consultas SQL de gestão

Foram desenvolvidas cinco consultas SQL para auxiliar na interpretação das informações armazenadas.

### Consulta 1 — Resumo das leituras por cultura

Apresenta a quantidade de leituras e os valores médios de temperatura, umidade e pH.

![Consulta 1](assets/consulta1.png)

### Consulta 2 — Acionamentos e tempo diário de irrigação

Apresenta a quantidade de acionamentos e o tempo total de funcionamento da bomba por dia.

![Consulta 2](assets/consulta2.png)

### Consulta 3 — Consumo estimado de água por mês

Apresenta o volume estimado de água utilizado durante cada mês de monitoramento.

![Consulta 3](assets/consulta3.png)

### Consulta 4 — Leituras fora das faixas de manejo

Identifica registros de umidade e pH que estão fora dos parâmetros cadastrados para a cultura.

![Consulta 4](assets/consulta4.png)

### Consulta 5 — Distribuição dos níveis de nutrientes

Apresenta a quantidade de ocorrências de cada nível de nitrogênio, fósforo e potássio.

![Consulta 5](assets/consulta5.png)

Todas as consultas estão disponíveis no arquivo `sql/consultas.sql`.

## 12. Estrutura do projeto

```text
Cap 1 - Etapas de uma Máquina Agrícola/
|
|-- assets/
|   |-- consulta1.png
|   |-- consulta2.png
|   |-- consulta3.png
|   |-- consulta4.png
|   |-- consulta5.png
|
|-- data/
|   |-- historico_leituras.csv
|   |-- historico_leituras_tratado.csv
|   |-- indicadores_gerais.csv
|   |-- indicadores_diarios.csv
|   |-- matriz_correlacao.csv
|
|-- graficos/
|   |-- 01_series_temporais.png
|   |-- 02_acionamento_bomba.png
|   |-- 03_distribuicao_sensores.png
|   |-- 04_matriz_correlacao.png
|
|-- scripts/
|   |-- gerar_dados.py
|   |-- analisar_dados.py
|   |-- carga_oracle.py
|
|-- sql/
|   |-- criar_tabelas.sql
|   |-- consultas.sql
|
|-- src/
|   |-- main.cpp
|   |-- Demais módulos da Fase 2
|
|-- include/
|-- lib/
|-- test/
|-- platformio.ini
|-- diagram.json
|-- wokwi.toml
|-- requirements.txt
|-- .env.example
|-- .gitignore
|-- README.md
```

## 13. Como executar o projeto

### 13.1. Instalar as dependências

```bash
python -m pip install -r requirements.txt
```

### 13.2. Gerar o histórico

```bash
python scripts/gerar_dados.py
```

### 13.3. Processar e analisar os dados

```bash
python scripts/analisar_dados.py
```

### 13.4. Configurar o Oracle

É necessário possuir acesso a uma instância Oracle Database 12c ou superior.

Execute o arquivo `sql/criar_tabelas.sql` em um schema no qual o usuário possua permissão para criar tabelas.

Crie um arquivo `.env` na raiz do projeto utilizando o modelo `.env.example`.

Configure as seguintes variáveis:

```env
ORACLE_USER=seu_usuario
ORACLE_PASSWORD=sua_senha
ORACLE_DSN="(DESCRIPTION=(ADDRESS=(PROTOCOL=TCP)(HOST=seu_host)(PORT=1521))(CONNECT_DATA=(SID=seu_sid)))"
```

O arquivo `.env` não deve ser publicado no GitHub.

### 13.5. Importar os dados

```bash
python -u scripts/carga_oracle.py
```

### 13.6. Executar as consultas

Abra o arquivo `sql/consultas.sql` no Oracle SQL Developer e execute as consultas individualmente.

## 14. Resultados alcançados

- Continuidade do sistema embarcado desenvolvido na Fase 2.
- Exportação das leituras do ESP32 em formato CSV.
- Geração de 552 registros históricos.
- Simulação de 92 dias de monitoramento.
- Tratamento e análise dos dados com Python.
- Cálculo de indicadores gerais e diários.
- Geração de quatro visualizações gráficas.
- Implementação de três tabelas relacionadas no Oracle.
- Importação dos dados tratados.
- Implementação e execução de cinco consultas SQL.

## 15. Limitações do projeto

- Os dados históricos foram gerados sinteticamente.
- Os níveis de nutrientes são categóricos.
- A probabilidade de chuva permanece fixa na simulação.
- O consumo de água é estimado.
- Os parâmetros de manejo são ilustrativos.
- A importação dos arquivos JSON e texto das fases anteriores não foi implementada.
- A solução possui finalidade acadêmica e não representa um sistema agrícola validado em campo.

## 16. Conclusão

A Fase 3 ampliou a solução desenvolvida anteriormente, acrescentando uma camada de armazenamento e análise de dados ao sistema de monitoramento agrícola.

A integração entre ESP32, Python e Oracle demonstra como informações provenientes de sistemas embarcados podem ser estruturadas, processadas e utilizadas para apoiar decisões de gestão.

Os indicadores, gráficos e consultas SQL disponibilizam informações relacionadas às condições agrícolas, aos acionamentos da bomba e ao consumo estimado de água.

---

**Projeto acadêmico — FIAP**

**Curso:** Inteligência Artificial
**Nome:** Pablo Leon Dimauro Gonzalez
**RM:** 567944
**Projeto:** FarmTech Solutions — Fase 3

**Link do video:** https://youtu.be/2pkLKm2m1eQ
