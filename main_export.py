# Arquivo: main_export.py
import pandas as pd
# Importa o módulo correto da subpasta 'core'
from core.generator import gerar_todas_apostas_validas, DATA_DIR, EXPORT_FILE_PATH
import time
import os
import sys

# Garante que o Python possa encontrar a pasta 'core'
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


def exportar_todas_apostas_para_excel():
    """ 
    Gera todas as apostas válidas e exporta para uma planilha. 
    Aviso: Pode levar alguns minutos e gerar um arquivo grande!
    """
    print("Iniciando a geração e filtragem de TODAS as combinações (25, 15)...")
    
    inicio = time.time()
    
    # Obtém o gerador de apostas válidas
    apostas_validas_generator = gerar_todas_apostas_validas()
    
    # Converte o gerador em uma lista de listas
    # ATENÇÃO: Se o número de combinações for muito grande, isso consumirá MUITA memória.
    # A Lotofácil tem 3.268.760 combinações totais. O filtro reduz bastante, mas pode ser lento.
    apostas_listas = [list(aposta) for aposta in apostas_validas_generator]
    
    total_encontradas = len(apostas_listas)
    
    fim = time.time()
    
    print(f"--- FIM DA GERAÇÃO ---")
    print(f"Total de apostas válidas encontradas: {total_encontradas}")
    print(f"Tempo total gasto: {fim - inicio:.2f} segundos")

    if total_encontradas > 0:
        # Cria o DataFrame
        colunas = [f'N{i}' for i in range(1, 16)]
        df = pd.DataFrame(apostas_listas, columns=colunas)
        
        # Garante que o diretório 'data' existe
        os.makedirs(DATA_DIR, exist_ok=True)
        
        # Salva o arquivo usando openpyxl para xlsx
        try:
            df.to_excel(EXPORT_FILE_PATH, index=False, engine='openpyxl')
            print(f"Sucesso! Planilha salva em: {EXPORT_FILE_PATH}")
        except Exception as e:
            print(f"Erro ao salvar a planilha de exportação: {e}")
            
    else:
        print("Nenhuma aposta válida encontrada com as regras atuais.")


if __name__ == '__main__':
    exportar_todas_apostas_para_excel()