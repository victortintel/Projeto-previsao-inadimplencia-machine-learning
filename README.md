## Previsão de Inadimplência — Projeto End-to-End (Python / Scikit-Learn)
- Projeto completo para prever inadimplência (default) a partir de dados cadastrais/financeiros. O notebook executa o fluxo fim-a-fim: ingestão (SQL/CSV), limpeza e enriquecimento (ViaCEP), EDA, preparação (codificação de categóricas e normalização), balanceamento (SMOTE), treino de modelos (Random Forest e SVM), avaliação com métricas de classificação e exportação de probabilidades junto aos dados originais.
Também salva o modelo com joblib para reuso.

-------------------------
### 📌 Objetivos:
- Estimar a probabilidade de inadimplência por cliente/contrato.
- Organizar um pipeline reproduzível do zero até a geração de saídas utilizáveis no negócio.
- Documentar métricas de desempenho (ex.: ROC-AUC, F1, precisão, recall, matriz de confusão).
- Entregar artefatos: arquivo Excel com prob_default e modelo serializado (.joblib).
--------------------------
### Visão Geral do Fluxo:
#### 1) Ingestão de Dados
- Leitura via SQL Server (PyODBC) ou arquivo CSV.
- Seleção de variáveis relevantes; conversão de tipos e datas.

#### 2) Limpeza & Enriquecimento
- Tratamento de valores ausentes e padronização.
- ViaCEP: consulta por CEP para derivar cidade e UF (com verificação de erro).
- Derivação de campos baseados em datas (ex.: idade no contrato).

#### 3) Análise Exploratória (EDA)

- Inspeção de distribuição de variáveis numéricas (histogramas/boxplots).
- Checagem do desbalanceamento da variável alvo; contagem por categorias.
- Relações univariadas/bivariadas com o alvo.

#### 4) Pré-processamento

- One-Hot Encoding para variáveis categóricas.
- Normalização/Escalonamento para numéricas (quando aplicável).

#### 5) Divisão Treino/Teste

- train_test_split estratificado para manter a proporção do alvo.

#### 6) Balanceamento

- SMOTE para lidar com desbalanceamento do alvo durante o treino.

#### 7) Modelagem

- RandomForestClassifier (com n_estimators configurado e random_state para reprodutibilidade).
- SVC (SVM) com probabilidade habilitada (quando aplicável).

#### 8) Avaliação

- ROC-AUC, accuracy, precision, recall, F1.
- Matriz de confusão.
- Comparação entre modelos e seleção do melhor para exportação.

#### 9) Exportação & Persistência

- Geração de outputs/df_com_probabilidades.xlsx com a coluna prob_default.
- Salvamento do modelo com joblib para uso posterior (models/modelo_pipeline.joblib).
---------------------------------
### Métricas e Gráficos (gerados no notebook)

- Métricas de classificação: ROC-AUC, precisão, recall, F1, acurácia.
- Matriz de confusão: interpretação de FP/FN/TP/TN.
- Gráficos de EDA: histogramas, boxplots, contagens categóricas (podem variar conforme as células executadas).
- Os valores exatos das métricas e as figuras são produzidos diretamente pelas células do notebook e podem variar por versão/dados utilizados.
-------------------------------------------------
### Execução

- Abra e rode o notebook:
notebooks/Projeto-previsao-Inadimplencia-Victor-Tintel.ipynb
- Execute as células em ordem. Ao final, você terá:
- Modelo salvo em: models/modelo_pipeline.joblib
- Probabilidades anexadas aos dados em: outputs/df_com_probabilidades.xlsx
- Métricas e gráficos exibidos no próprio notebook.

----------------------------------------------------
### Decisões de Implementação

-SMOTE aplicado para endereçar o desbalanceamento do alvo.
- One-Hot Encoding para categóricas com suporte a categorias não vistas.
- Normalização para estabilizar a escala de variáveis numéricas quando necessário.
- Random Forest e SVM comparados; seleção do melhor modelo para persistência.
- Exportação em Excel para facilitar consumo por áreas de negócio.
---------------------------------------------------

