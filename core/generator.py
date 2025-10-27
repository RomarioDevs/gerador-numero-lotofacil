# Arquivo: core/generator.py (antigo generador.py)
import pandas as pd
import numpy as np
import os
from datetime import datetime
import random
from typing import List, Tuple, Optional, Generator
from itertools import combinations

# O nome do ficheiro Excel onde as apostas serão salvas.
FILE_PATH = 'apostas.xlsx' 
# Onde o arquivo grande de exportação será salvo (usado por main_export.py)
DATA_DIR = 'data'
EXPORT_FILE_PATH = os.path.join(DATA_DIR, 'todas_apostas_validas.xlsx')

def carregar_planilha() -> pd.DataFrame:
    """ 
    Carrega o DataFrame de apostas do ficheiro Excel.
    Se o ficheiro não existir ou falhar ao carregar, cria um DataFrame vazio.
    """
    # Nomes das 15 colunas para os números + a coluna da data
    colunas = [f'N{i}' for i in range(1, 16)] + ['Data_Geracao']
    
    if os.path.exists(FILE_PATH):
        try:
            # Tenta ler o ficheiro
            # Usar 'openpyxl' como engine para compatibilidade
            df = pd.read_excel(FILE_PATH, engine='openpyxl', index_col=None)
            # Garante que o DataFrame tenha as colunas corretas
            if all(col in df.columns for col in colunas):
                return df
        except Exception as e:
            # Em caso de erro, loga e recria.
            print(f"Erro ao carregar a planilha: {e}. Criando um novo ficheiro.")
            pass

    # Cria um DataFrame vazio com as colunas corretas
    df = pd.DataFrame(columns=colunas)
    try:
        df.to_excel(FILE_PATH, index=False, engine='openpyxl')
    except Exception as e:
        print(f"Erro ao salvar a planilha vazia: {e}")
        
    return df

def salvar_aposta(aposta: List[int]) -> pd.DataFrame:
    """
    Salva uma nova aposta na planilha Excel.
    Retorna o DataFrame atualizado.
    """
    # Garante que a aposta tem exatamente 15 números e estão ordenados
    aposta = sorted(aposta)
    if len(aposta) != 15:
        raise ValueError("A aposta deve conter exatamente 15 números.")
        
    df = carregar_planilha()
    
    # Cria a nova linha (Série) com os 15 números e a data
    novo_registro = aposta + [datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
    
    # Cria um novo DataFrame com a nova linha
    colunas_registro = [f'N{i}' for i in range(1, 16)] + ['Data_Geracao']
    novo_df_row = pd.DataFrame([novo_registro], columns=colunas_registro)
    
    # Concatena o novo registro ao DataFrame existente
    df_atualizado = pd.concat([df, novo_df_row], ignore_index=True)
    
    # Salva o DataFrame de volta no Excel, substituindo o antigo
    try:
        df_atualizado.to_excel(FILE_PATH, index=False, engine='openpyxl')
    except Exception as e:
        print(f"Erro ao salvar a aposta na planilha: {e}")
        
    return df_atualizado

# --- Funções de Análise e Regras ---

def check_sequencia_maxima(aposta: List[int], max_seq: int = 5) -> bool:
    """ Verifica se a aposta tem uma sequência máxima de números consecutivos. """
    count = 1
    for i in range(1, len(aposta)):
        if aposta[i] == aposta[i-1] + 1:
            count += 1
            if count > max_seq:
                return False  # Falhou na regra
        else:
            count = 1
    return True # Passou na regra

def check_salto_maximo(aposta: List[int], max_salto: int = 6) -> bool:
    """ Verifica se a aposta tem um salto máximo (diferença entre números) que não exceda o limite. """
    for i in range(1, len(aposta)):
        if aposta[i] - aposta[i-1] > max_salto:
            return False # Falhou na regra
    return True # Passou na regra

def is_aposta_valida(aposta: List[int]) -> bool:
    """ 
    Combina todas as regras de validação. 
    Aqui você pode adicionar mais regras inteligentes (ímpares/pares, primos, quadrantes, etc.)
    """
    # 1. Deve ter 15 números únicos entre 1 e 25
    if len(aposta) != 15 or len(set(aposta)) != 15 or min(aposta) < 1 or max(aposta) > 25:
        return False
        
    # 2. Verifica a Sequência Máxima (e.g., não mais que 5 números seguidos)
    if not check_sequencia_maxima(aposta, max_seq=5):
        return False
        
    # 3. Verifica o Salto Máximo (e.g., diferença máxima de 6 entre números)
    if not check_salto_maximo(aposta, max_salto=6):
        return False

    # 4. Outras Regras Comuns na Lotofácil:
    # 8 a 10 números ímpares (em 15 números, o ideal é 7-9 ou 8-10 ímpares)
    impares = len([n for n in aposta if n % 2 != 0])
    if not (impares >= 7 and impares <= 11): # Ajustei para uma margem mais realista 7-11
        return False
        
    # 9 a 12 números primos (2, 3, 5, 7, 11, 13, 17, 19, 23)
    primos_total = {2, 3, 5, 7, 11, 13, 17, 19, 23}
    primos_na_aposta = len(set(aposta).intersection(primos_total))
    if not (primos_na_aposta >= 5 and primos_na_aposta <= 10): # Ajustei para uma margem 5-10
        return False

    return True

def gerar_aposta_valida(max_tentativas: int = 1000) -> Tuple[Optional[List[int]], bool]:
    """ 
    Gera uma aposta aleatória que satisfaça as regras de validação.
    Retorna (aposta, sucesso).
    """
    todos_numeros = list(range(1, 26))
    tentativas = 0
    
    while tentativas < max_tentativas:
        # Gera uma aposta aleatória
        aposta = sorted(random.sample(todos_numeros, 15))
        
        if is_aposta_valida(aposta):
            return aposta, True
        
        tentativas += 1
        
    return None, False

def gerar_todas_apostas_validas() -> Generator[Tuple[int, ...], None, None]:
    """ 
    Gera TODAS as 3,268,760 combinações da Lotofácil (25 escolhe 15) 
    e filtra apenas as que satisfazem as regras.
    Esta função é um gerador para economizar memória, mas ainda é LENTA!
    """
    todos_numeros = list(range(1, 26))
    
    # Itera sobre todas as combinações de 15 números
    for aposta_tuple in combinations(todos_numeros, 15):
        # Converte para lista para poder usar as funções de checagem
        aposta_list = list(aposta_tuple) 
        
        if is_aposta_valida(aposta_list):
            yield aposta_tuple # Retorna a aposta como uma tupla válida

# --- Funções de Análise do Histórico ---

def gerar_dicas_analise(df_apostas: pd.DataFrame) -> List[str]:
    """ 
    Gera um conjunto de dicas e estatísticas baseadas no histórico de apostas.
    """
    dicas = []
    
    # Colunas para os números (N1 até N15)
    num_cols = [f'N{i}' for i in range(1, 16)]
    
    if len(df_apostas) < 1:
        dicas.append("Histórico de apostas vazio. Gere sua primeira aposta!")
        return dicas
        
    # 1. Repetição da última aposta (Apenas se houver pelo menos 2 registros)
    if len(df_apostas) >= 2:
        # A penúltima aposta é usada como referência para calcular a repetição
        penultima_aposta = set(df_apostas.iloc[-2][num_cols].tolist())
        ultima_aposta = set(df_apostas.iloc[-1][num_cols].tolist())
        
        # A quantidade de repetições da penúltima na última aposta
        repeticoes = len(penultima_aposta.intersection(ultima_aposta))
        dicas.append(f"A última aposta repetiu **{repeticoes}** números da penúltima (Ideal: 8 a 10).")

    # 2. Números mais e menos frequentes
    all_numbers = df_apostas[num_cols].values.flatten()
    if all_numbers.size > 0:
        freq = pd.Series(all_numbers).value_counts()
        
        # Top 5 mais frequentes
        top_freq = freq.head(5)
        top_freq_str = ", ".join([f'{int(n)} ({c})' for n, c in top_freq.items()])
        dicas.append(f"Números **mais frequentes** (Top 5): {top_freq_str}.")

        # Top 5 menos frequentes (considera apenas números que já apareceram)
        bottom_freq = freq.tail(5)
        # Filtra os que aparecem menos de 2 vezes
        bottom_freq = bottom_freq[bottom_freq <= 2] 
        bottom_freq_str = ", ".join([f'{int(n)} ({c})' for n, c in bottom_freq.items()])
        
        if bottom_freq_str:
            dicas.append(f"Números **menos frequentes** (Últimos 5, com 2 ou menos aparições): {bottom_freq_str}.")
        else:
            dicas.append("Todos os números já apareceram mais de 2 vezes.")
            
    # 3. Análise Ímpares/Pares
    contagens_impares = df_apostas[num_cols].apply(lambda row: len([n for n in row if n % 2 != 0]), axis=1)
    
    impares_med = contagens_impares.mean()
    impares_ult = contagens_impares.iloc[-1]
    
    dicas.append(f"Média de Ímpares no histórico: **{impares_med:.1f}** (Ideal: 7 a 9). A última aposta teve **{impares_ult}**.")
    
    return dicas