import pandas as pd
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows

def leitor(df):
        return pd.read_excel(df)

def tratar_cliente(df, coluna):
        col_id_cliente = df.copy()
        col_id_cliente[coluna] = col_id_cliente[coluna].astype(str) # Converte a coluna id_cliente para o tipo string.
        col_id_cliente[coluna] = col_id_cliente[coluna].str.extract(r'(\d+)') # Extrai apenas os dígitos da coluna id_cliente
        col_id_cliente[coluna] = pd.to_numeric(col_id_cliente[coluna]).astype('Int64') # Converte a coluna id_cliente para o tipo inteiro.
        return col_id_cliente

def tratar_nome(df, coluna):
        col_nome = df.copy()
        col_nome[coluna] = col_nome[coluna].replace(r'^\s*$', pd.NA, regex=True)
        col_nome[coluna] = col_nome[coluna].str.strip() # Remove os espaços em branco no início e no final da string.
        col_nome[coluna] = col_nome[coluna].str.replace(r'\s+', ' ', regex=True) # Substitui múltiplos espaços por um único espaço.
        col_nome[coluna] = col_nome[coluna].str.title() # Converte a string para o formato de título.
        return col_nome


def limpar_documentos(df, coluna):
        col_documento = df.copy()
        col_documento[coluna] = col_documento[coluna].astype(str).str.replace(r'\D', '', regex=True).str.strip() # Remove todos os caracteres não numéricos e espaços extras.
        col_documento[coluna] = col_documento[coluna].replace(r'^\s*$', pd.NA, regex=True) # Substitui valores vazios por NaN.
        tamanho_documento = col_documento[coluna].str.len() # Calcula o tamanho de cada documento.
        # 2. Cria a coluna 'tipo_documento' com base na quantidade de números
        col_documento['tipo_documento'] = np.select(
        [
                tamanho_documento == 11,
                tamanho_documento == 14
        ],
        ['CPF', 'CNPJ'],
        default='documento_invalido'
        )

        # Substitui valores vazios na coluna 'tipo_documento' por NaN
        col_documento.loc[col_documento[coluna].isna(), 'tipo_documento'] = pd.NA

        # 4. Cria a coluna 'documento_valido' checando o tamanho exato e sequências repetidas
        # (Evita que números como '00000000000' ou '11111111111' passem como válidos)
        valido = (
            ((col_documento['tipo_documento'] == 'CPF') & (col_documento[coluna].str.len() == 11)) |
            ((col_documento['tipo_documento'] == 'CNPJ') & (col_documento[coluna].str.len() == 14))
        )

        # Verifica se todos os caracteres do documento são iguais (ex: 11111111111)
        nao_repetido = ~col_documento[coluna].str.match(r'^(\d)\1+$', na=False)
        sequencia_crescente = "012345678901234"
        sequencia_decrescente = "987654321098765"

        eh_sequencial = col_documento[coluna].apply(
        lambda doc: (str(doc) in sequencia_crescente or str(doc) in sequencia_decrescente) if pd.notna(doc) else False
        )
        nao_sequencial = ~eh_sequencial

        # Junta as validações estruturais
        col_documento['documento_valido'] = valido & nao_repetido & nao_sequencial
        
        # Se o documento for nulo, deixa o valido como nulo ou False
        col_documento.loc[col_documento['tipo_documento'].isna(), 'documento_valido'] = False
        

        return col_documento


def tratar_data(df, coluna):
        col_data = df.copy()
        col_data[coluna] = pd.to_datetime(col_data[coluna], errors='coerce', format = 'mixed') # Converte a coluna data para o tipo datetime, tratando erros como NaT.
        data_hoje = pd.Timestamp.now() # Captura a data atual do sistema
        col_data.loc[col_data[coluna] > data_hoje, coluna] = pd.NaT
        
        # Capturando a data exatamente.
        ano_atual = data_hoje.year
        mes_atual = data_hoje.month
        dia_atual = data_hoje.day
    
        # Verifica se a pessoa já fez aniversário no ano atual (Retorna True ou False)
        # Se o mês/dia atual for MENOR que o de nascimento, a condição avalia como True (vale 1)
        fez_aniversario = (mes_atual < col_data[coluna].dt.month) | \
                      ((mes_atual == col_data[coluna].dt.month) & (dia_atual < col_data[coluna].dt.day))
    
        # Calcula a idade descontando 1 se ainda não fez aniversário
        col_data['idade'] = ano_atual - col_data[coluna].dt.year - fez_aniversario
        col_data.loc[(col_data['idade'] < 0) | (col_data['idade'] > 120), 'idade'] = pd.NA
        col_data[coluna] = col_data[coluna].dt.date
        col_data['idade'] = col_data['idade'].astype('Int64')


        return col_data


def validar_telefone(num):
                if pd.isna(num) or num is None or str(num).strip().lower() == 'nan' or not str(num).strip(): # Proteção contra valores nulos/NaN do pandas e strings vazia
                    return pd.NA

                numero = str(num).strip()  # Remove espaços em branco no início e no final.
                tamanho = len(numero)
                if tamanho in [10,11]:
                        return f"55{numero}"
                elif tamanho in [12,13] and numero.startswith('55'):
                        return numero
                elif tamanho in [8,9]:
                        return pd.NA
                else:
                        return pd.NA

def tratar_telefone(df, coluna):
        col_telefone = df.copy()
        col_telefone['contem_letras'] = col_telefone[coluna].astype(str).str.contains(r'[a-zA-Z]', regex=True) # Identificando se há letras.
        col_telefone[coluna] = col_telefone[coluna].astype(str).str.replace(r'\D', '', regex=True).str.strip() # Remove todos os caracteres não numéricos e espaços extras.
        col_telefone[coluna] = col_telefone[coluna].replace(r'^\s*$', pd.NA, regex=True) # Substitui valores vazios por NaN.
        col_telefone['telefone_padrao'] = col_telefone[coluna].apply(validar_telefone)
        col_telefone.loc[col_telefone['contem_letras']== True, 'telefone_padrao'] = pd.NA
        col_telefone['telefone_valido'] = col_telefone['telefone_padrao'].notna()

                
        return col_telefone



def tratar_email(df, coluna):
        col_email = df.copy()
        col_email[coluna] = col_email[coluna].astype(str).str.lower().str.replace(r'\s+', '', regex=True) # Remove espaços em branco no início e no final.
        col_email[coluna] = col_email[coluna].replace(['', 'nan'], pd.NA) # Substitui valores vazios por NaN.
        regex_email = r'^[a-z0-9._-]+@[a-z0-9.-]+\.[a-z]{2,}$'
        col_email['email_valido'] = col_email[coluna].str.match(regex_email, na=False) # Validando o formato.
        col_email['email_padronizado'] = col_email[coluna] # Criando coluna com valores padronizados apenas para os emails válidos.
        col_email.loc[~col_email['email_valido'],'email_padronizado'] = pd.NA # Usando o perador ~(not) para negar a condição, ou seja, se o email for inválido, substitui por NaN.


        return col_email


def tratar_cadastro(df, coluna):
        col_cadastro = df.copy()
        col_cadastro[coluna] = pd.to_datetime(col_cadastro[coluna], errors = 'coerce', format = 'mixed') # Converte a coluna data para o tipo datetime, tratando erros como NaT.
        data_hoje = pd.Timestamp.now() # Captura a data atual do sistema
        col_cadastro.loc[col_cadastro[coluna] > data_hoje,coluna] = pd.NaT
        col_cadastro[coluna] = col_cadastro[coluna].dt.date
        
        return col_cadastro


def tratar_valor(df, coluna):
        col_valor = df.copy()
        col_valor[coluna] = col_valor[coluna].astype(str).str.replace('R$', '', regex=False).str.strip() 
        com_virgula = col_valor[coluna].str.contains(',', na=False)
        col_valor.loc[com_virgula, coluna] = (col_valor.loc[com_virgula, coluna].str.replace('.', '', regex=False).str.replace(',', '.', regex=False))# Retirando o ponto de milhar e substituindo a vírgula por ponto.
        col_valor[coluna] = pd.to_numeric(col_valor[coluna], errors='coerce') # Converte a coluna valor_compra para o tipo float, tratando erros como NaN.
        col_valor.loc[col_valor[coluna] < 0, coluna] = np.nan # Substitui valores negativos por NaN.
        
        return col_valor


def validar(df):
        col_validar = df.copy()
        col_validar['registro_valido'] = col_validar.notna().all(axis = 1)

        return col_validar


def motivos(df):
        col_motivos = df.copy()

        def problemas(row):
                row.isna().index[row.isna()]
                colunas_nulas = row.index[row.isna()].tolist()
                return [f'{col}_invalido' for col in colunas_nulas]

        col_motivos['motivos_invalidacao'] = col_motivos.apply(problemas, axis = 1)

        return col_motivos



def exportar_relatorio_qualidade_excel(df: pd.DataFrame, nome_arquivo: str = "relatorio_data_quality.xlsx") -> None:

    df_exportacao = df.astype(object).fillna('')
    """
    Exporta um DataFrame para Excel com formatação profissional de Qualidade de Dados.
    
    A função aplica:
    - Estilização do cabeçalho (Azul e negrito).
    - Auto-ajuste da largura das colunas.
    - Congelamento da primeira linha.
    - Formatação condicional: Linhas verdes (válidas) e vermelhas/laranjas (inválidas)
      baseado na coluna 'registro_valido'.
      
    Parâmetros:
    df (pd.DataFrame): O DataFrame a ser exportado.
    nome_arquivo (str): O nome do arquivo Excel de saída (padrão: "relatorio_data_quality.xlsx").
    """

    for col in df_exportacao.columns:
           df_exportacao[col] = df_exportacao[col].apply(lambda x: ",".join(str(item) for item in x) if isinstance(x, list) else x)
    # 1. Instanciar a pasta de trabalho do Excel e definir a aba
    wb = Workbook()
    ws = wb.active
    ws.title = "Governança - Data Quality"

    # 2. Definir Estilos Visuais
    estilo_cabecalho = Font(bold=True, color="FFFFFF")
    fundo_cabecalho = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")  # Azul Escuro
    fundo_valido = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")     # Verde Suave
    fundo_invalido = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")   # Laranja Suave

    bordas = Border(
        left=Side(style='thin', color='D9D9D9'),
        right=Side(style='thin', color='D9D9D9'),
        top=Side(style='thin', color='D9D9D9'),
        bottom=Side(style='thin', color='D9D9D9')
    )

    # 3. Transferir os dados do DataFrame para a planilha e formatar o cabeçalho
    for r_idx, row in enumerate(dataframe_to_rows(df_exportacao, index=False, header=True), 1):
        ws.append(row)
        for c_idx, cell in enumerate(ws[r_idx], 1):
            cell.border = bordas
            cell.alignment = Alignment(vertical="center")
            
            if r_idx == 1:
                cell.font = estilo_cabecalho
                cell.fill = fundo_cabecalho
                cell.alignment = Alignment(horizontal="center", vertical="center")

    # 4. Formatação Condicional (Verde para válido, Laranja para inválido)
    if "registro_valido" in df.columns:
        idx_valido = df.columns.get_loc("registro_valido")
        for row in ws.iter_rows(min_row=2, max_col=ws.max_column):
            is_valid = row[idx_valido].value
            for cell in row:
                cell.fill = fundo_valido if is_valid else fundo_invalido

    # 5. Ajustar a largura das colunas automaticamente
    for col in ws.columns:
        max_length = 0
        col_letter = col[0].column_letter
        for cell in col:
            try:
                if cell.value is not None and len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except Exception:
                pass
        ws.column_dimensions[col_letter].width = max_length + 4

    # 6. Congelar a primeira linha (cabeçalho)
    ws.freeze_panes = "A2"

    # 7. Salvar o arquivo final
    wb.save(nome_arquivo)
    print(f"✅ Relatório de qualidade exportado com sucesso para: {nome_arquivo}")


