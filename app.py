# Arquivo: app.py
from flask import Flask, render_template, request, redirect, url_for, session
from core.generator import (
    gerar_aposta_valida,
    salvar_aposta,
    carregar_planilha,
    gerar_dicas_analise
)

# Inicialização da aplicação Flask
app = Flask(__name__, template_folder='templates') 
# Chave secreta para segurança - O Flask usa isso para gerenciar a sessão
app.config['SECRET_KEY'] = 'uma_chave_secreta_muito_forte_e_aleatoria' 

@app.route('/', methods=['GET', 'POST'])
def index():
    """ 
    Rota principal. Lida com a geração de apostas via POST e exibe os resultados via GET.
    """
    if request.method == 'POST':
        # --- LÓGICA DE GERAÇÃO ---
        aposta, sucesso = gerar_aposta_valida()
        
        if sucesso:
            # 1. Salva a aposta no Excel
            salvar_aposta(aposta) 
            # 2. Armazena a aposta na sessão para exibir após o redirecionamento
            session['last_aposta'] = aposta
            session['sucesso'] = True
        else:
            session['last_aposta'] = "Não foi possível gerar uma aposta válida após 1000 tentativas. Tente novamente."
            session['sucesso'] = False
        
        # Padrão: Redireciona para a mesma página, forçando uma requisição GET.
        # Isso previne o erro 405 e o pop-up "Confirmar reenvio de formulário".
        return redirect(url_for('index'))

    # --- LÓGICA DE EXIBIÇÃO (GET) ---
    
    # Recupera os dados da sessão (dados temporários da última POSTagem)
    aposta_gerada = session.pop('last_aposta', None)
    sucesso = session.pop('sucesso', False)
    
    # Carrega o histórico para gerar as dicas
    df_apostas = carregar_planilha()
    dicas = gerar_dicas_analise(df_apostas)
    
    return render_template(
        'index.html', 
        aposta=aposta_gerada,
        dicas=dicas,
        sucesso=sucesso
    )

@app.route('/historico')
def historico():
    """ Rota para visualizar todas as apostas salvas. """
    df = carregar_planilha()
    
    # Converte o DataFrame para HTML
    tabela_html = df.to_html(classes='table table-striped', index=False, justify='left')

    return render_template('results.html', tabela_html=tabela_html)


if __name__ == '__main__':
    # Configuração de PATH para encontrar módulos (importante para 'core.generator')
    import sys
    import os
    # Adiciona o diretório atual ao path do Python
    sys.path.append(os.path.dirname(os.path.abspath(__file__))) 
    
    print("---------------------------------------------------------")
    print("Iniciando o servidor Flask. Use APENAS este endereço:")
    print("http://127.0.0.1:5000/")
    print("---------------------------------------------------------")
    # Inicia o servidor Flask com debug mode
    app.run(debug=True)