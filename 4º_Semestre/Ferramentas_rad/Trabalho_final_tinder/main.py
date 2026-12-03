import wx
from model.database import inicializar_banco
from views.telas_adotante import TelaInicial


if __name__ == "__main__":
    # 1. Prepara a infraestrutura de dados antes de abrir qualquer janela:
    
    inicializar_banco()
    
    # 2. Inicializa o motor gráfico do wxPython.
   
    app = wx.App(False)
    
    # 3. Instancia e exibe a Tela 1 (Menu Principal de navegação).
    frame = TelaInicial(None)
    frame.Show()
    
    # 4. Inicia o loop principal de eventos (mantém o programa aberto escutando cliques).
    app.MainLoop()