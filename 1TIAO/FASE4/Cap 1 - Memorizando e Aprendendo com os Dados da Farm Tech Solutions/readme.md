# 🌱 FarmTech Solutions — Fase 4

## Memorizando e Aprendendo com os Dados da FarmTech Solutions

**Instituição:** FIAP  
**Curso:** Inteligência Artificial  
**Projeto:** FarmTech Solutions  
**Fase:** 4

---

## 1. Sobre o projeto

A quarta fase do projeto FarmTech Solutions tem como objetivo evoluir a solução de automação agrícola desenvolvida nas fases anteriores, incorporando técnicas de Machine Learning, modelagem de dados, visualização interativa e segurança da informação.

A solução utiliza o histórico de leituras agrícolas armazenado no banco de dados Oracle durante a Fase 3 para desenvolver um modelo de classificação capaz de recomendar o acionamento do sistema de irrigação.

Além disso, foi desenvolvida uma aplicação Streamlit para monitoramento dos sensores, análise das previsões e gerenciamento de ocorrências agrícolas.

## 2. Objetivos

- Reutilizar os dados históricos armazenados no Oracle.
- Realizar tratamento e análise de correlação dos dados.
- Desenvolver um modelo de Machine Learning utilizando Scikit-learn.
- Comparar o desempenho do modelo com a regra fixa da Fase 2.
- Expandir a estrutura do banco de dados.
- Implementar o registro de ocorrências agrícolas.
- Desenvolver um painel interativo utilizando Streamlit.
- Aplicar mecanismos de autenticação e integridade dos registros.

## 3. Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python | Processamento de dados e desenvolvimento da aplicação |
| Pandas | Manipulação e tratamento dos dados |
| NumPy | Operações numéricas |
| Scikit-learn | Treinamento e avaliação do modelo |
| Matplotlib | Visualização dos resultados |
| Seaborn | Análise estatística e gráficos |
| Oracle Database | Armazenamento relacional |
| Oracle SQL Developer | Consultas e gerenciamento do banco |
| Oracle SQL Developer Data Modeler | Modelagem de dados |
| Streamlit | Interface de monitoramento |
| Joblib | Persistência do modelo treinado |
| Python-dotenv | Gerenciamento de variáveis de ambiente |
| bcrypt | Proteção da senha de autenticação |
| HMAC-SHA256 | Verificação de integridade dos eventos |
| ESP32 / Wokwi | Base de simulação desenvolvida nas fases anteriores |

## 4. Evolução do projeto

| Fase | Desenvolvimento |
|---|---|
| Fase 1 | Desenvolvimento inicial da solução agrícola |
| Fase 2 | Automação da irrigação utilizando sensores e regras condicionais |
| Fase 3 | Geração de dados históricos, análise estatística e integração com Oracle |
| Fase 4 | Machine Learning, expansão do banco, Streamlit e segurança da informação |

## 5. Arquitetura da solução

A arquitetura foi organizada em módulos independentes, separando o armazenamento, processamento, treinamento e apresentação dos dados.

```mermaid
flowchart TD
    A[ESP32 e Wokwi - Fases anteriores] --> B[Histórico agrícola simulado]
    B --> C[(Oracle Database)]
    C --> D[Extração e tratamento dos dados]
    D --> E[Análise de correlação]
    E --> F[Treinamento do Machine Learning]
    F --> G[Validação do modelo]
    G --> H[Modelo treinado]
    G --> I[Previsões de teste]
    I --> C
    C --> J[Serviços Python]
    H --> J
    J --> K[Aplicação Streamlit]
    K --> L[Monitoramento agrícola]
    K --> M[Recomendações de irrigação]
    K --> N[Ocorrências agrícolas]
    K --> O[Autenticação]
    O --> P[Serviço de auditoria]
    P --> C
```

O histórico utilizado no treinamento foi gerado por simulação Python na Fase 3. Não existe uma comunicação em tempo real entre o ESP32 e o painel Streamlit nesta implementação.

## 6. Base de dados

A base de dados utilizada foi extraída diretamente do Oracle, preservando os registros desenvolvidos na Fase 3.

### 6.1. Características do dataset

| Indicador | Valor |
|---|---:|
| Total de registros | 552 |
| Data inicial | 01/08/2026 |
| Data final | 31/10/2026 |
| Intervalo entre leituras | 4 horas |
| Registros com bomba desligada | 450 |
| Registros com bomba ligada | 102 |
| Registros inválidos removidos | 0 |
| Origem dos dados | Simulação Python |

### 6.2. Atributos analisados

| Atributo | Descrição |
|---|---|
| Temperatura | Temperatura ambiental em °C |
| Umidade | Umidade do solo em percentual |
| pH | Potencial hidrogeniônico |
| Nitrogênio | Nível simulado de nitrogênio |
| Fósforo | Nível simulado de fósforo |
| Potássio | Nível simulado de potássio |
| Probabilidade de chuva | Percentual simulado |
| Estado da bomba | Variável-alvo da classificação |

### 6.3. Tratamento dos dados

Durante a preparação do dataset, foram realizadas verificações de:

- Valores ausentes.
- Registros duplicados.
- Tipos de dados.
- Valores fora dos intervalos permitidos.
- Consistência da variável-alvo.
- Ordenação cronológica das leituras.

Todos os 552 registros foram considerados válidos.

## 7. Análise de correlação

A correlação de Pearson foi utilizada para avaliar a relação entre os atributos e o estado da bomba, considerando apenas os registros destinados ao treinamento.

| Atributo | Correlação aproximada |
|---|---:|
| Umidade | -0,6681 |
| Temperatura | 0,4055 |
| pH | -0,0408 |
| Nitrogênio | 0,0225 |
| Fósforo | -0,0425 |
| Potássio | -0,0117 |

A umidade apresentou a maior relação com o acionamento da irrigação, seguida pela temperatura.

A probabilidade de chuva permaneceu constante em 30% durante a simulação, impossibilitando a avaliação de sua correlação.

## 8. Desenvolvimento do Machine Learning

### 8.1. Algoritmo utilizado

Foi utilizado o algoritmo Decision Tree Classifier, disponibilizado pela biblioteca Scikit-learn.

A árvore de decisão foi escolhida por apresentar:

- Facilidade de interpretação.
- Capacidade de representar decisões condicionais.
- Baixa complexidade computacional.
- Possibilidade de visualizar os critérios utilizados na classificação.
- Compatibilidade com o problema de classificação binária.

A variável-alvo representa o estado da bomba:

- Classe 0: não irrigar.
- Classe 1: irrigar.

### 8.2. Divisão do dataset

Os dados foram separados cronologicamente, evitando utilizar registros futuros durante o treinamento.

| Conjunto | Registros | Proporção aproximada |
|---|---:|---:|
| Treinamento | 441 | 80% |
| Teste | 111 | 20% |
| Total | 552 | 100% |

### 8.3. Comparação dos modelos

Foram desenvolvidas duas configurações:

**Modelo completo:**

- Temperatura.
- Umidade.
- pH.
- Nitrogênio.
- Fósforo.
- Potássio.

**Modelo reduzido:**

- Temperatura.
- Umidade.

A avaliação foi realizada utilizando TimeSeriesSplit, com cinco divisões temporais.

O modelo reduzido foi selecionado considerando o F1-score médio e a menor quantidade de atributos.

![Comparação dos modelos](graficos/05_comparacao_modelos.png)

### 8.4. Importância dos atributos

| Atributo | Importância |
|---|---:|
| Umidade | 92,54% |
| Temperatura | 7,46% |

![Importância dos atributos](graficos/06_importancia_atributos.png)

### 8.5. Árvore de decisão

O modelo selecionado foi configurado com profundidade máxima igual a quatro.

![Árvore de decisão](graficos/07_arvore_decisao.png)

## 9. Avaliação do modelo

O modelo foi avaliado utilizando os 111 registros reservados para teste.

### 9.1. Métricas

| Métrica | Resultado |
|---|---:|
| Acurácia | 100% |
| Precisão | 100% |
| Recall | 100% |
| F1-score | 100% |
| Previsões corretas | 111 |
| Previsões incorretas | 0 |

### 9.2. Matriz de confusão

| Classe real / prevista | Não irrigar | Irrigar |
|---|---:|---:|
| Não irrigar | 90 | 0 |
| Irrigar | 0 | 21 |

![Matriz de confusão](graficos/08_matriz_confusao.png)

### 9.3. Comparação com a regra fixa

A regra desenvolvida na Fase 2 considera as condições de temperatura, umidade e probabilidade de chuva.

```python
irrigar = (
    umidade < 50
    or (
        temperatura > 35
        and umidade < 70
    )
) and prob_chuva < 60
```

Foram comparadas três estratégias:

| Estratégia | Acurácia no teste |
|---|---:|
| Machine Learning | 100% |
| Regra fixa | 100% |
| Baseline — sempre desligada | 81,08% |

![Comparação das estratégias](graficos/09_comparacao_estrategias.png)

![Comparação temporal das previsões](graficos/10_previsoes_temporais.png)

### 9.4. Interpretação dos resultados

O modelo conseguiu reproduzir os padrões de acionamento presentes no histórico simulado.

Entretanto, os estados da bomba utilizados como variável-alvo foram originalmente definidos pela regra fixa da Fase 2.

Portanto, a acurácia de 100% demonstra a capacidade de reproduzir essa lógica no conjunto de teste, mas não comprova a eficácia agronômica da irrigação em condições reais.

## 10. Modelagem do banco de dados

A estrutura desenvolvida na Fase 3 foi expandida, preservando os dados existentes e mantendo o prefixo FT3 nas tabelas.

### 10.1. Entidades

| Tabela | Responsabilidade |
|---|---|
| FT3_CULTURAS | Cadastro das culturas agrícolas |
| FT3_TALHOES | Cadastro das áreas de cultivo |
| FT3_SENSORES | Identificação dos sensores |
| FT3_LEITURAS | Histórico das leituras |
| FT3_LEITURA_SENSOR | Associação entre leituras e sensores |
| FT3_IRRIGACAO | Histórico dos acionamentos |
| FT3_OCORRENCIAS | Registro de ocorrências agrícolas |
| FT3_PREVISOES | Armazenamento das previsões |
| FT3_AUDITORIA | Registro de eventos de segurança |

### 10.2. Relacionamentos

```mermaid
erDiagram
    FT3_CULTURAS ||--o{ FT3_TALHOES : possui
    FT3_CULTURAS ||--o{ FT3_LEITURAS : referencia
    FT3_TALHOES ||--o{ FT3_SENSORES : possui
    FT3_TALHOES ||--o{ FT3_LEITURAS : registra
    FT3_TALHOES ||--o{ FT3_OCORRENCIAS : apresenta
    FT3_LEITURAS ||--o{ FT3_LEITURA_SENSOR : associa
    FT3_SENSORES ||--o{ FT3_LEITURA_SENSOR : participa
    FT3_LEITURAS ||--o| FT3_IRRIGACAO : origina
    FT3_LEITURAS ||--o{ FT3_PREVISOES : recebe
```

A tabela FT3_AUDITORIA possui estrutura independente, permitindo registrar eventos de segurança sem depender diretamente das entidades agrícolas.

### 10.3. Modelo relacional

O modelo relacional foi desenvolvido utilizando Oracle SQL Developer Data Modeler.

<!-- INSERIR PRINT DO MODELO RELACIONAL -->
<!-- ![Modelo relacional](docs/modelagem/modelo_relacional.png) -->

### 10.4. Integração dos dados

Após a expansão do banco, foram vinculados os registros históricos ao talhão e aos sensores cadastrados.

| Informação | Quantidade |
|---|---:|
| Talhões | 1 |
| Sensores | 6 |
| Leituras históricas | 552 |
| Associações entre leituras e sensores | 3.312 |
| Previsões armazenadas | 111 |

## 11. Aplicação Streamlit

A aplicação foi organizada em páginas independentes, permitindo consultar os dados agrícolas e executar simulações de Machine Learning.

### 11.1. Página principal

Apresenta uma visão geral da operação agrícola, incluindo:

- Quantidade de talhões e sensores.
- Total de leituras.
- Acionamentos da irrigação.
- Volume estimado de água.
- Ocorrências agrícolas.
- Desempenho do Machine Learning.

<!-- INSERIR PRINT DA PAGINA PRINCIPAL -->
<!-- ![Página principal](assets/dashboard_principal.png) -->

### 11.2. Monitoramento agrícola

Permite acompanhar a evolução histórica das variáveis ambientais e do sistema de irrigação.

Funcionalidades:

- Filtros por talhão e período.
- Gráficos de temperatura, umidade e pH.
- Monitoramento dos nutrientes NPK.
- Histórico de acionamento da bomba.
- Volume estimado de água.
- Exportação dos registros em CSV.

<!-- INSERIR PRINT DO MONITORAMENTO -->
<!-- ![Monitoramento](assets/dashboard_monitoramento.png) -->

<!-- INSERIR PRINT DA ABA IRRIGACAO -->
<!-- ![Irrigação](assets/dashboard_irrigacao.png) -->

### 11.3. Previsões de irrigação

A página permite simular diferentes condições ambientais e comparar as recomendações do Machine Learning com a regra fixa.

Também apresenta:

- Métricas de classificação.
- Matriz de confusão.
- Resultados da validação cruzada.
- Importância dos atributos.
- Árvore de decisão.
- Histórico das previsões armazenadas no Oracle.

<!-- INSERIR PRINT DO SIMULADOR -->
<!-- ![Simulador](assets/dashboard_previsoes.png) -->

<!-- INSERIR PRINT DA VALIDACAO -->
<!-- ![Validação](assets/dashboard_validacao.png) -->

### 11.4. Ocorrências agrícolas

Foi desenvolvido um módulo para cadastro, consulta e edição manual de ocorrências identificadas no campo.

Cada ocorrência possui:

- Talhão.
- Data e horário.
- Tipo de ocorrência.
- Gravidade.
- Observação.

Foram cadastrados três exemplos para demonstração.

| Data | Tipo | Gravidade |
|---|---|---|
| 15/08/2026 | Praga | Média |
| 10/09/2026 | Estresse hídrico | Alta |
| 20/10/2026 | Deficiência nutricional | Baixa |

<!-- INSERIR PRINT DO CADASTRO -->
<!-- ![Cadastro de ocorrências](assets/dashboard_ocorrencias.png) -->

## 12. Segurança da informação

### 12.1. Proteção das credenciais

As credenciais do banco Oracle e as configurações de autenticação foram armazenadas em variáveis de ambiente, utilizando o arquivo `.env`.

O arquivo foi separado do código-fonte para evitar a exposição de informações sensíveis no repositório.

### 12.2. Autenticação

Foi implementado um mecanismo de autenticação simples no Streamlit.

A senha é protegida utilizando bcrypt, e o controle da sessão é realizado por meio do session_state do Streamlit.

A aplicação exige autenticação antes da apresentação dos dados agrícolas.

<!-- INSERIR PRINT DA TELA DE LOGIN -->
<!-- ![Autenticação](assets/dashboard_login.png) -->

### 12.3. Auditoria e integridade

Foi desenvolvido um serviço de auditoria integrado à tabela FT3_AUDITORIA.

O mecanismo utiliza HMAC-SHA256 para gerar um código de integridade associado aos dados de cada evento.

A chave secreta permanece armazenada fora do banco de dados.

O serviço permite:

- Registrar eventos de segurança.
- Consultar os registros armazenados.
- Recalcular os códigos de integridade.
- Identificar inconsistências nos registros.

A geração e a verificação do HMAC foram testadas com sucesso após o ajuste da precisão dos timestamps.

A integração automática dos eventos de autenticação foi desenvolvida, mas ainda necessita de validação integrada.

<!-- INSERIR PRINT DA VERIFICACAO DE INTEGRIDADE -->
<!-- ![Auditoria](assets/auditoria_integridade.png) -->

### 12.4. Análise simplificada de riscos

| Ativo | Ameaça | Vetor | Probabilidade estimada | Impacto | Medida de proteção |
|---|---|---|---|---|---|
| Credenciais Oracle | Vazamento | Publicação no GitHub | Média | Alto | Variáveis de ambiente |
| Painel Streamlit | Acesso indevido | Credenciais inválidas | Média | Alto | Autenticação |
| Senha de acesso | Exposição | Armazenamento inadequado | Média | Alto | bcrypt |
| Banco de dados | Injeção SQL | Entradas da aplicação | Média | Alto | Consultas parametrizadas |
| Registros de auditoria | Alteração indevida | Acesso ao banco | Baixa | Alto | HMAC-SHA256 |
| Histórico agrícola | Perda de dados | Falha ou exclusão | Média | Alto | Backups recomendados |

A classificação dos riscos é qualitativa e representa uma estimativa para o contexto acadêmico do projeto.

## 13. Estrutura do projeto

```text
Cap 1 - Memorizando e Aprendendo com os Dados da Farm Tech Solutions/
├── app.py
├── assets/
├── data/
│   ├── dataset_oracle.csv
│   ├── dataset_ml.csv
│   ├── dataset_treino.csv
│   ├── dataset_teste.csv
│   ├── correlacao_atributos_ml.csv
│   ├── resultados_validacao_cruzada.csv
│   ├── resultados_folds.csv
│   ├── importancia_atributos.csv
│   ├── previsoes_teste.csv
│   ├── metricas_teste.csv
│   ├── matriz_confusao.csv
│   └── divergencias_modelo.csv
├── docs/
│   └── modelagem/
├── graficos/
├── models/
│   ├── modelo_irrigacao.joblib
│   └── metadados_modelo.json
├── pages/
│   ├── 1_Monitoramento.py
│   ├── 2_Previsoes.py
│   └── 3_Ocorrencias.py
├── scripts/
│   ├── extrair_dados.py
│   ├── preparar_dataset.py
│   ├── treinar_modelo.py
│   ├── avaliar_modelo.py
│   ├── carga_previsoes.py
│   └── gerar_hash_senha.py
├── services/
│   ├── database.py
│   ├── monitoramento.py
│   ├── previsoes.py
│   ├── ocorrencias.py
│   ├── auth.py
│   └── auditoria.py
├── sql/
│   ├── criar_tabelas.sql
│   ├── expandir_banco.sql
│   └── vincular_historico.sql
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

A estrutura apresentada destaca os principais arquivos utilizados na Fase 4. Os arquivos herdados das fases anteriores também foram preservados.

## 14. Instruções de execução

### 14.1. Instalar as dependências

```bash
python -m pip install -r requirements.txt
```

### 14.2. Configurar as variáveis de ambiente

Criar um arquivo `.env` utilizando o `.env.example` como referência.

```dotenv
ORACLE_USER=
ORACLE_PASSWORD=
ORACLE_DSN=

APP_USER=
APP_PASSWORD_HASH=

AUDIT_SECRET=
```

Para gerar o hash da senha:

```bash
python scripts/gerar_hash_senha.py
```

Para gerar a chave de auditoria:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

As credenciais e chaves reais não devem ser publicadas no GitHub.

### 14.3. Preparar o banco de dados

A Fase 4 utiliza como base o banco Oracle desenvolvido na Fase 3.

Para uma base existente que ainda não tenha sido expandida, executar os scripts:

```text
sql/expandir_banco.sql
sql/vincular_historico.sql
```

Esses scripts representam a migração inicial da estrutura e não devem ser executados novamente sobre um banco já migrado.

### 14.4. Executar o pipeline de Machine Learning

```bash
python -m scripts.extrair_dados
python scripts/preparar_dataset.py
python scripts/treinar_modelo.py
python scripts/avaliar_modelo.py
python -m scripts.carga_previsoes
```

Essa etapa é necessária caso seja preciso reconstruir os datasets e o modelo.

### 14.5. Executar o Streamlit

```bash
python -m streamlit run app.py
```

A aplicação estará disponível normalmente em:

http://localhost:8501

## 15. Limitações e trabalhos futuros

- O histórico agrícola é composto por dados simulados.
- O modelo reproduz padrões definidos pela regra fixa de irrigação.
- A probabilidade de chuva não foi incorporada ao modelo treinado.
- As recomendações não representam previsões meteorológicas ou de umidade futura.
- O painel não realiza acionamento físico da irrigação.
- As probabilidades retornadas pelo modelo não foram calibradas.
- A autenticação foi desenvolvida para demonstração local.
- A auditoria automática das alterações de ocorrências permanece pendente.
- A verificação individual por HMAC não detecta a exclusão de registros inteiros.
- O modelo lógico e o dicionário de dados formal ainda precisam ser finalizados.

Como evolução futura, recomenda-se utilizar dados reais de sensores, incorporar informações meteorológicas variáveis e ampliar os mecanismos de segurança e rastreabilidade.

## 16. Conclusão

A Fase 4 da FarmTech Solutions permitiu integrar conhecimentos de Machine Learning, banco de dados, desenvolvimento de aplicações e segurança da informação em uma solução de monitoramento agrícola.

O reaproveitamento dos dados da Fase 3 possibilitou desenvolver e avaliar um modelo de classificação, enquanto a aplicação Streamlit centralizou a visualização dos indicadores, das recomendações de irrigação e das ocorrências agrícolas.

Os resultados demonstram a viabilidade técnica da integração entre os componentes desenvolvidos, respeitando as limitações da simulação utilizada.

## 17. Vídeo demonstrativo

**Link:** [Apresentação da FarmTech Solutions — Fase 4](https://youtu.be/-48dtw5wtVk)

---
**Nome:** Pablo Leon Dimauro Gonzalez
**RM:** 567944

**FarmTech Solutions | FIAP | Inteligência Artificial — 2026**