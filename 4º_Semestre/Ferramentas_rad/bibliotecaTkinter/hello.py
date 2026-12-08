import tkinter as tk

# Cria a janela principal
janela = tk.Tk()
janela.title("Meu primeiro programa")
janela.geometry("300x150")

# Cria e posiciona o texto na janela
mensagem = tk.Label(janela, text="Hello Word!", font=("Arial", 20))
mensagem.pack(expand=True)

# Mantém a janela aberta e processa os eventos
janela.mainloop()