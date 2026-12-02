import wx
from model.database import inicializar_banco
from views.telas_adotante import TelaInicial

# Ponto de entrada da aplicação: garante que este código só execute
# quando o arquivo main.py for rodado diretamente (e não quando importado).
if __name__ == "__main__":
    # 1. Prepara a infraestrutura de dados antes de abrir qualquer janela:
    # cria o banco 'adocao_pl', as 4 tabelas e cadastra os dados iniciais (seed).
    inicializar_banco()
    
    # 2. Inicializa o motor gráfico do wxPython.
    # O parâmetro False evita redirecionar mensagens de erro para uma janela pop-up separada.
    app = wx.App(False)
    
    # 3. Instancia e exibe a Tela 1 (Menu Principal de navegação).
    frame = TelaInicial(None)
    frame.Show()
    
    # 4. Inicia o loop principal de eventos (mantém o programa aberto escutando cliques).
    app.MainLoop()