import wx
from model.database import inicializar_banco
from views.telas_adotante import TelaInicial


if __name__ == "__main__":
    inicializar_banco()
    app = wx.App(False)
    frame = TelaInicial(None)
    frame.Show()
    app.MainLoop()