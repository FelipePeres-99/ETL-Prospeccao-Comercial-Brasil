import pandas as pd

import os



# --- CONFIGURAÇÕES ---

# Caminho para a pasta com os arquivos CSV/dados brutos descompactados da Receita

pasta_dados_brutos = r"C:\Users\ti\OneDrive\Documentos\_Projetos Power BI\Comercial\Prospecção\dados_brutos"



# Caminho completo e nome do arquivo CSV final que será gerado

arquivo_saida = r"C:\Users\ti\OneDrive\Documentos\_Projetos Power BI\Comercial\Prospecção\scripts\Prospeccao_Brasil_Ativos.csv"

# --- FIM DAS CONFIGURAÇÕES ---



print("=============================================")

print(" Iniciando Processamento Dados Abertos CNPJ ")

print("=============================================")

print(f"Lendo arquivos de: {pasta_dados_brutos}")

print(f"Salvando resultado em: {arquivo_saida}")

print("---------------------------------------------")



# --- 1. Carregar Dicionários (CNAEs e Municípios) ---

print("1/5: Carregando dicionários (CNAEs, Municípios)...")

try:

    path_cnaes = os.path.join(pasta_dados_brutos, "F.K03200$Z.D51011.CNAECSV")

    df_cnaes = pd.read_csv(path_cnaes, delimiter=';', encoding='latin-1', header=None, names=['codigo_cnae', 'descricao_cnae'], dtype=str) # Ler códigos como string inicialmente

    print(f"  OK: Carregado {len(df_cnaes)} CNAEs.")



    path_municipios = os.path.join(pasta_dados_brutos, "F.K03200$Z.D51011.MUNICCSV")

    df_municipios = pd.read_csv(path_municipios, delimiter=';', encoding='latin-1', header=None, names=['codigo_municipio', 'nome_municipio'], dtype={'codigo_municipio': str}) # Ler código como string

    print(f"  OK: Carregado {len(df_municipios)} Municípios.")



except FileNotFoundError as e:

    print(f"--- ERRO ---")

    print(f"Arquivo de dicionário não encontrado: {e}.")

    print(f"Verifique se os nomes dos arquivos CNAE e Municípios estão corretos no script e na pasta.")

    print(f"--------------")

    exit()

except Exception as e:

    print(f"--- ERRO ao carregar dicionários: {e} ---")

    exit()

print("---------------------------------------------")



# --- 2. Processar Empresas (Capital Social e Razão Social) ---

print("2/5: Processando arquivos de Empresas...")

lista_dfs_empresas = []

for i in range(10): # Arquivos de 0 a 9

    # Construindo o nome do arquivo conforme seu exemplo

    nome_arquivo_empresa = f"K3241.K03200Y{i}.D51011.EMPRECSV"

    path_empresa = os.path.join(pasta_dados_brutos, nome_arquivo_empresa)

    print(f"  Tentando ler: {nome_arquivo_empresa}")

    try:

        # Colunas (base 0): 0=CNPJ_BASE, 1=RAZAO_SOCIAL, 4=CAPITAL_SOCIAL

        df_temp = pd.read_csv(

            path_empresa,

            delimiter=';',

            encoding='latin-1',

            header=None,

            usecols=[0, 1, 4],

            names=['cnpj_base', 'razao_social', 'capital_social'],

            dtype={'cnpj_base': str} # Garante CNPJ_BASE como texto

        )

        # Limpeza Capital Social

        df_temp['capital_social'] = df_temp['capital_social'].astype(str).str.replace('.', '', regex=False).str.replace(',', '.', regex=False) # Remove separador de milhar, troca vírgula decimal por ponto

        df_temp['capital_social'] = pd.to_numeric(df_temp['capital_social'], errors='coerce').fillna(0)



        lista_dfs_empresas.append(df_temp)

        print(f"    OK: Processado {len(df_temp)} linhas.")

    except FileNotFoundError:

        print(f"    AVISO: Arquivo não encontrado, pulando.")

    except Exception as e:

        print(f"    ERRO ao processar {nome_arquivo_empresa}: {e}")



if not lista_dfs_empresas:

    print("--- ERRO: Nenhum arquivo de Empresas foi processado. Verifique os nomes dos arquivos na pasta dados_brutos ---")

    exit()



df_empresas = pd.concat(lista_dfs_empresas, ignore_index=True)

print(f"  OK: Total de {len(df_empresas)} registros de Empresas carregados.")

del lista_dfs_empresas # Libera memória

print("---------------------------------------------")



# --- 3. Processar Estabelecimentos (CORREÇÃO FINAL NO FILTRO 'ATIVA') ---
print("3/5: Processando arquivos de Estabelecimentos (Filtrando para SC, PR, RS)...")
lista_dfs_estabelecimentos_ativos_sul = []
situacoes_encontradas = set()
ufs_encontradas = set()
estados_sul = ['SC', 'PR', 'RS']

for i in range(10): # Arquivos de 0 a 9
    # Construindo o nome do arquivo (Assumindo que o arquivo 0 também segue o padrão)
    nome_arquivo_est = f"K3241.K03200Y{i}.D51011.ESTABELE" # <<< VERIFIQUE O NOME DO ARQUIVO 0 NA SUA PASTA
    path_est = os.path.join(pasta_dados_brutos, nome_arquivo_est)
    print(f"  Tentando ler: {nome_arquivo_est}")
    try:
        df_chunk_iter = pd.read_csv(
            path_est, delimiter=';', encoding='latin-1', header=None,
            usecols=[0, 1, 2, 5, 11, 19, 20, 21, 22, 23, 24, 27],
            names=['cnpj_base', 'cnpj_ordem', 'cnpj_dv', 'situacao_cadastral', 'codigo_cnae', 'uf', 'codigo_municipio', 'ddd1', 'telefone1', 'ddd2', 'telefone2', 'email'],
            dtype=str,
            chunksize=500000
        )

        linhas_lidas_arquivo = 0
        linhas_ativas_regiao = 0
        for df_chunk in df_chunk_iter:
            linhas_lidas_arquivo += len(df_chunk)
            # DEBUG: Coleta valores únicos (mantido para segurança)
            situacoes_encontradas.update(df_chunk['situacao_cadastral'].astype(str).str.strip().unique())
            ufs_encontradas.update(df_chunk['uf'].astype(str).str.strip().unique())

            # Filtro CORRIGIDO: Procurando pela string '02' (ATIVA) e UF na lista
            df_filtrado = df_chunk[
                (df_chunk['situacao_cadastral'].astype(str).str.strip() == '02') & # <<< FILTRO CORRIGIDO AQUI
                (df_chunk['uf'].isin(estados_sul))
            ].copy()
            if not df_filtrado.empty:
                linhas_ativas_regiao += len(df_filtrado)
                # ... (limpeza de email e append na lista continuam iguais) ...
                df_filtrado['email'] = df_filtrado['email'].str.lower().str.strip()
                df_filtrado.loc[~df_filtrado['email'].str.contains('@', na=False), 'email'] = None
                lista_dfs_estabelecimentos_ativos_sul.append(df_filtrado)

        print(f"    -> Arquivo {nome_arquivo_est}: Lidas {linhas_lidas_arquivo} linhas, encontradas {linhas_ativas_regiao} ativas na região Sul.")

    # ... (o resto do try/except continua igual) ...
    except FileNotFoundError:
        print(f"    AVISO: Arquivo não encontrado, pulando. Verifique o nome do arquivo na pasta.") # Mensagem atualizada
    except pd.errors.EmptyDataError:
         print(f"    AVISO: Arquivo {nome_arquivo_est} está vazio, pulando.")
    except Exception as e:
        # ... (tratamento de erros de permissão etc. continua igual) ...
        if isinstance(e, PermissionError):
             print(f"    ERRO DE PERMISSÃO: Não foi possível ler {nome_arquivo_est}. Verifique se o arquivo não está aberto ou bloqueado.")
        else:
             print(f"    ERRO ao processar {nome_arquivo_est}: {e}")


# <<< Impressão dos valores únicos movida para APÓS o loop >>>
print("---------------------------------------------")
print("Valores únicos encontrados na coluna 'situacao_cadastral' (após processar todos os arquivos):")
print(sorted(list(situacoes_encontradas)))
print("Valores únicos encontrados na coluna 'uf' (após processar todos os arquivos):")
print(sorted(list(ufs_encontradas)))
print("---------------------------------------------")


# (O resto do Bloco 3 e o script continuam iguais...)
# ... (código para concatenar, criar cnpj_completo, verificar se a lista está vazia, etc.) ...
if not lista_dfs_estabelecimentos_ativos_sul:
    print("--- AVISO/ERRO: Nenhum estabelecimento ATIVO encontrado para SC, PR, RS após correções. Verifique os dados e os filtros. ---") # Mensagem atualizada
    colunas_est = ['cnpj_base', 'cnpj_ordem', 'cnpj_dv', 'situacao_cadastral', 'codigo_cnae', 'uf', 'codigo_municipio', 'ddd1', 'telefone1', 'ddd2', 'telefone2', 'email', 'cnpj_completo']
    df_estabelecimentos_ativos = pd.DataFrame(columns=colunas_est) # Cria DF vazio
else:
    df_estabelecimentos_ativos = pd.concat(lista_dfs_estabelecimentos_ativos_sul, ignore_index=True)
    print(f"  OK: Total de {len(df_estabelecimentos_ativos)} estabelecimentos ATIVOS encontrados na região Sul (SC, PR, RS).")
    del lista_dfs_estabelecimentos_ativos_sul
    df_estabelecimentos_ativos['cnpj_completo'] = df_estabelecimentos_ativos['cnpj_base'] + df_estabelecimentos_ativos['cnpj_ordem'] + df_estabelecimentos_ativos['cnpj_dv']

print("---------------------------------------------")
# (Blocos 4, 5, 6, 7 continuam iguais)
# --- 4. Juntar (Merge) DataFrames ---

print("4/5: Juntando informações (Estabelecimentos + Empresas + CNAEs + Municípios)...")



# Juntar Estabelecimentos com Empresas

df_final = pd.merge(df_estabelecimentos_ativos, df_empresas, on='cnpj_base', how='left')

del df_empresas # Libera memória

del df_estabelecimentos_ativos # Libera memória

# Juntar com CNAEs

# Converter chaves para tipo numérico ANTES do merge para garantir compatibilidade

df_final['codigo_cnae'] = pd.to_numeric(df_final['codigo_cnae'], errors='coerce')

df_cnaes['codigo_cnae'] = pd.to_numeric(df_cnaes['codigo_cnae'], errors='coerce')

df_final = pd.merge(df_final, df_cnaes, on='codigo_cnae', how='left')

del df_cnaes # Libera memória



# Juntar com Municípios

# Converter chaves para tipo string ANTES do merge

df_final['codigo_municipio'] = df_final['codigo_municipio'].astype(str)

df_municipios['codigo_municipio'] = df_municipios['codigo_municipio'].astype(str)

df_final = pd.merge(df_final, df_municipios, on='codigo_municipio', how='left')

del df_municipios # Libera memória



print("  OK: Junção concluída.")

print("---------------------------------------------")



# --- 5. Criar Faixa Capital, Selecionar Colunas e Salvar ---

print("5/5: Criando Faixa Capital, selecionando colunas e salvando arquivo final...")



# Criar Faixa Capital

bins = [-1, 50000, 200000, 1000000, 10000000, float('inf')] # 0 a 50k, 50k a 200k, etc.

labels = ['0-50k', '50k-200k', '200k-1M', '1M-10M', '10M+']

# Garante que capital_social seja numérico e preenche NaNs antes do pd.cut

df_final['capital_social'] = pd.to_numeric(df_final['capital_social'], errors='coerce')

df_final['faixa_capital'] = pd.cut(df_final['capital_social'].fillna(-1), bins=bins, labels=labels, right=False)



# Selecionar e Renomear Colunas Finais

colunas_finais = [

    'razao_social', 'cnpj_completo', 'nome_municipio', 'uf',

    'codigo_cnae', 'descricao_cnae', 'faixa_capital',

    'ddd1', 'telefone1', 'ddd2', 'telefone2', 'email'

]

colunas_existentes = [col for col in colunas_finais if col in df_final.columns] # Garante que só selecionamos colunas que existem

df_resultado = df_final[colunas_existentes].copy()



df_resultado.rename(columns={

    'razao_social': 'Nome Empresa', 'cnpj_completo': 'CNPJ', 'nome_municipio': 'Cidade', 'uf': 'Estado',

    'codigo_cnae': 'CNAE Codigo', 'descricao_cnae': 'CNAE Descricao', 'faixa_capital': 'Faixa Capital',

    'ddd1': 'DDD1', 'telefone1': 'Telefone1', 'ddd2': 'DDD2', 'telefone2': 'Telefone2', 'email': 'Email'

}, inplace=True)



# Salvar Arquivo Final

try:

    df_resultado.to_csv(arquivo_saida, index=False, sep=';', encoding='utf-8-sig') # utf-8-sig é bom para Excel ler acentos

    print(f"  OK: Arquivo final salvo com sucesso em: {arquivo_saida}")

    print(f"  Total de {len(df_resultado)} empresas ATIVAS no arquivo.")

except Exception as e:

    print(f"--- ERRO ao salvar o arquivo final: {e} ---")



print("---------------------------------------------")

print("=============================================")

print(" Processamento Concluído! ")

print("=============================================")