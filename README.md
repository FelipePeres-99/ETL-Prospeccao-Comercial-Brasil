# ETL-Prospeccao-Comercial-Brasil
Script Python para processar Dados Abertos CNPJ e gerar base de prospecção.

# Processamento de Dados Abertos CNPJ (Receita Federal) com Python/Pandas

## 🎯 Objetivo

Este projeto automatiza o processo de Extração, Transformação e Carga (ETL) dos Dados Abertos CNPJ, disponibilizados pela Receita Federal do Brasil. O objetivo principal é gerar uma base de dados limpa, filtrada e enriquecida, pronta para ser utilizada em ferramentas de Business Intelligence (como o Power BI) para análises de prospecção comercial B2B.

Nesta versão, o script foca em extrair empresas **ativas** localizadas na **Região Sul do Brasil (SC, PR, RS)**, mas pode ser facilmente adaptado para outras regiões ou para o país inteiro.

## 💾 Fonte dos Dados

Os dados brutos são provenientes dos arquivos públicos disponibilizados pela Receita Federal:
* **Dados Abertos CNPJ:** [https://dados.gov.br/dados/conjuntos-dados/cadastro-nacional-da-pessoa-juridica-cnpj](https://dados.gov.br/dados/conjuntos-dados/cadastro-nacional-da-pessoa-juridica-cnpj)

Os arquivos utilizados incluem:
* Empresas (Dados da Matriz)
* Estabelecimentos (Dados de Matriz e Filiais - Fonte principal para filtros)
* CNAEs (Dicionário de Atividades Econômicas)
* Municípios (Dicionário de Municípios)
* Simples - Dados do Simples Nacional

O layout e a descrição detalhada de cada campo podem ser encontrados no arquivo `cnpj-metadados` disponibilizado pela Receita.

## ⚙️ Processo ETL Realizado pelo Script (`processar_cnpj.py`)

O script Python utiliza a biblioteca Pandas para realizar as seguintes etapas:

1.  **Carregamento dos Dicionários:** Leitura dos arquivos de CNAEs e Municípios para memória.
2.  **Processamento de Empresas:** Leitura iterativa (arquivo por arquivo) dos dados das empresas, selecionando CNPJ Base, Razão Social e Capital Social. Realiza a limpeza e conversão do Capital Social para formato numérico.
3.  **Processamento de Estabelecimentos:** Leitura iterativa e em blocos (`chunking`) dos arquivos de estabelecimentos para otimizar o uso de memória.
    * **Filtragem:** Seleciona apenas estabelecimentos com **Situação Cadastral = '2' (ATIVA)** e **UF = 'SC', 'PR' ou 'RS'**.
    * **Seleção de Colunas:** Extrai CNPJ (base, ordem, dv), CNAE Principal, UF, Código do Município e dados de contato (Telefones e Email).
    * **Limpeza:** Aplica limpeza básica nos e-mails (minúsculas, remove sem '@').
    * **Criação do CNPJ Completo.**
4.  **Junção (Merge):** Combina os dataframes processados (Estabelecimentos Ativos da Região Sul + Empresas + CNAEs + Municípios) utilizando as chaves apropriadas (`cnpj_base`, `codigo_cnae`, `codigo_municipio`).
5.  **Enriquecimento:** Cria a coluna `Faixa Capital` com base nos valores do Capital Social, utilizando faixas pré-definidas.
6.  **Seleção Final e Renomeação:** Seleciona e renomeia as colunas de interesse para o arquivo final.
7.  **Exportação:** Salva o dataframe resultante em um arquivo CSV (`Prospeccao_Brasil_Ativos.csv`), utilizando ponto e vírgula (`;`) como separador e codificação `utf-8-sig` para compatibilidade com Excel.

## 🛠️ Tecnologias Utilizadas

* **Python:** Linguagem usada para criar o arquivo
* **Pandas:** Para manipulação e processamento dos dados.
