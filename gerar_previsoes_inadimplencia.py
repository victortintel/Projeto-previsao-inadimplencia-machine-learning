#Importação de pacotes
def gerar_previsoes_inadimplencia():
    import warnings
    import pandas as pd    
    import pymssql as sql
    import urllib.request
    import pyodbc
    import json
    import joblib
    from sklearn.svm import SVC        
    from sklearn.preprocessing import MinMaxScaler
    from sklearn.preprocessing import OneHotEncoder            
    warnings.filterwarnings("ignore")         
    print("Bibliotecas Carregadas...")


    conexao = pyodbc.connect("DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=DESKTOP-SUHMG7B;"   # se for instância nomeada use DESKTOP-SUHMG7B\\SQLEXPRESS
    "DATABASE=PROJETO;"
    "UID=projeto_usuario_python;"
    "PWD=123456;"
    "Encrypt=Yes;"
    "TrustServerCertificate=Yes;")
    df_original = pd.read_sql_query('select * from DADOS_COLETADOS_ERP', conexao)
    conexao.close()
    print("Novos dados importados")    

    mediana_bens_moveis = df_original.loc[df_original['QT_BENS_MOVEIS'] <= 3, 'QT_BENS_MOVEIS'].median()
    mediana_renda = df_original.loc[df_original['RENDA_MENSAL_CLIENTE'] <= 15000, 'RENDA_MENSAL_CLIENTE'].median()
    mediana_taxa = df_original.loc[df_original['TAXA_AO_ANO'] >= 8, 'TAXA_AO_ANO'].median()

    df_original.loc[df_original['QT_BENS_MOVEIS'] > 3, 'QT_BENS_MOVEIS'] = mediana_bens_moveis
    df_original.loc[df_original['RENDA_MENSAL_CLIENTE'] > 15000, 'RENDA_MENSAL_CLIENTE'] = mediana_renda
    df_original.loc[df_original['TAXA_AO_ANO'] < 8, 'TAXA_AO_ANO'] = mediana_taxa

    df_original['QT_BENS_MOVEIS'] = df_original['QT_BENS_MOVEIS'].fillna(df_original['QT_BENS_MOVEIS'].median())
    df_original['QT_FILHOS'] = df_original['QT_FILHOS'].fillna(df_original['QT_FILHOS'].median())

    df_original['QT_BENS_MOVEIS'] = df_original['QT_BENS_MOVEIS'].astype(int)
    df_original['QT_FILHOS'] = df_original['QT_FILHOS'].astype(int)

    df_original['DATA_ASSINATURA_CONTRATO'] = pd.to_datetime(df_original['DATA_ASSINATURA_CONTRATO'])
    df_original['DATA_NASCIMENTO'] = pd.to_datetime(df_original['DATA_NASCIMENTO'])

    df_original['IDADE_NO_CONTRATO'] = ((df_original['DATA_ASSINATURA_CONTRATO'] - df_original['DATA_NASCIMENTO']).dt.days // 365).astype('Int64')

    df_ceps = (df_original[['CIDADE_DO_CLIENTE']].rename(columns={'CIDADE_DO_CLIENTE': 'CEP'}))
    df_ceps['CEP'] = df_ceps['CEP'].astype(str).str.strip()
    df_ceps = df_ceps.drop_duplicates(subset=['CEP']).reset_index(drop=True)

    for idx, row in df_ceps.iterrows():
        cep = row.CEP.replace('-','')
        url = 'https://viacep.com.br/ws/%s/json/' % cep
        headers = {'User-Agent': 'Autociencia/1.0'}
        requisicao = urllib.request.Request(url, headers= headers, method='GET')
        cliente = urllib.request.urlopen(requisicao)
        conteudo = cliente.read().decode('utf-8')
        endereco = json.loads(conteudo)
        cliente.close()    

        if "cep" in endereco:
            df_ceps.at[idx, 'CIDADE'] = endereco['localidade']
            df_ceps.at[idx, 'ESTADO'] = endereco['estado']
            df_ceps.at[idx, 'UF'] = endereco['uf']
        else:
            df_ceps.at[idx, 'CIDADE'] = 'Não Localizado'
            df_ceps.at[idx, 'ESTADO'] = 'Não Localizado'
            df_ceps.at[idx, 'UF'] = 'Não Localizado'

    df_original.rename(columns={'CIDADE_DO_CLIENTE': 'CEP'}, inplace=True)

    df_original = df_original.merge(df_ceps[['CEP', 'ESTADO', 'UF']], on='CEP', how='left')

    df_original.reset_index(drop=True, inplace=True)

    colunas = ['SEXO', 'TEMPO_CLIENTE_BANCO', 'TIPO_FINANCIAMENTO', 'VALOR_FINANCIADO',
        'VALOR_PARCELA', 'VALOR_TOTAL_PAGAR', 'TAXA_AO_ANO', 'PRAZO_FINANCIAMENTO', 'RENDA_MENSAL_CLIENTE', 
        'QT_PC_ATRASO', 'QT_DIAS_PRIMEIRO_ATRASO', 'QT_TOTAL_PC_PAGAS', 'QT_BENS_MOVEIS', 'CASA_PROPRIA', 
        'VL_ALUGUEL', 'ESTADO_CIVIL', 'QT_FILHOS', 'RESTRICAO_NOME', 'IDADE_NO_CONTRATO','UF', 'INADIMPLENTE']

    df_dados = pd.DataFrame(df_original, columns=colunas)


    variaveis_categoricas_nominais = ['SEXO','TIPO_FINANCIAMENTO','CASA_PROPRIA','ESTADO_CIVIL','RESTRICAO_NOME','UF']
    encoder = OneHotEncoder(sparse_output=False)
    one_hot_encoded = encoder.fit_transform(df_dados[variaveis_categoricas_nominais])
    one_hot_df = pd.DataFrame(one_hot_encoded, columns=encoder.get_feature_names_out(variaveis_categoricas_nominais))
    df_dados = pd.concat([df_dados, one_hot_df], axis=1)
    df_dados = df_dados.drop(variaveis_categoricas_nominais, axis=1)

    PREDITORAS = df_dados.drop(['INADIMPLENTE'], axis = 1)

    Normalizador = MinMaxScaler()
    dados_normalizados = Normalizador.fit_transform(PREDITORAS)
    
    print("Dados tratados...")

    svm = joblib.load('modelo_treinado.pk')

    previsoes = svm.predict(dados_normalizados)
    probabilidades = svm.predict_proba(dados_normalizados)

    df_original['PREVISOES'] = previsoes
    df_original['PROBABILIDADES'] = probabilidades[:, 1]

    print("Previsões geradas...")

    columns = ['NUMERO_CONTRATO', 'ESTADO', 'UF', 'PREVISOES', 'PROBABILIDADES']
    df_conversao = pd.DataFrame(df_original, columns=columns)    
    
    conexao = pyodbc.connect("DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=DESKTOP-SUHMG7B;"   # se for instância nomeada use DESKTOP-SUHMG7B\\SQLEXPRESS
    "DATABASE=PROJETO;"
    "UID=projeto_usuario_python;"
    "PWD=123456;"
    "Encrypt=Yes;"
    "TrustServerCertificate=Yes;")
    cursor = conexao.cursor()

    for index,row in df_conversao.iterrows():
        sql_insert = "INSERT INTO METRICAS_GERADAS_MODELO_PREDITIVO (NUMERO_CONTRATO, ESTADO, UF, PREVISOES, PROBABILIDADES) VALUES (%s, %s, %s, %s, %s)"
        val = (row['NUMERO_CONTRATO'],row['ESTADO'],row['UF'],row['PREVISOES'],row['PROBABILIDADES'])    
        cursor.execute(sql_insert, val)
        conexao.commit()
    
    cursor.execute('EXEC SP_INPUT_RESULTADOS_MODELOS')            
    cursor.execute('TRUNCATE TABLE METRICAS_GERADAS_MODELO_PREDITIVO')
    conexao.commit()
    conexao.close()
    
    print("Tabelas Atualizadas! Processo Concluído com Sucesso")     
      

def principal():
    gerar_previsoes_inadimplencia()    


if __name__ == "__main__":
    principal()    

