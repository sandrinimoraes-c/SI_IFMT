import os
import wx
from model.database import SessionLocal, Animal, Adotante, InteresseAdocao


class TelaInicial(wx.Frame):
    
    """Tela 1: Menu Principal de Navegação (Porta de entrada para Adotantes e ONGs)"""
    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        self.SetTitle("AdotaPL - Sistema de Adoção Responsável (Pontes e Lacerda)")
        self.SetSize((460, 360))
        self._construir_interface()
        self.Centre()

    def _construir_interface(self):
        panel = wx.Panel(self)
        
        # BoxSizer VERTICAL empilha os widgets de cima para baixo automaticamente
        vbox = wx.BoxSizer(wx.VERTICAL)

        lbl_titulo = wx.StaticText(panel, label="🐾 AdotaPL")
        lbl_titulo.SetFont(wx.Font(20, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
        vbox.Add(lbl_titulo, 0, wx.TOP | wx.CENTER, 25)

        lbl_sub = wx.StaticText(panel, label="Conectando animais resgatados a novos lares em Pontes e Lacerda")
        vbox.Add(lbl_sub, 0, wx.ALL | wx.CENTER, 10)

        vbox.AddSpacer(20)

        # Botões de navegação principal
        btn_adotar = wx.Button(panel, label="🐶 Quero Adotar um Animal", size=(300, 45))
        btn_adotar.SetBackgroundColour(wx.Colour(46, 160, 67))
        btn_adotar.SetForegroundColour(wx.WHITE)
        vbox.Add(btn_adotar, 0, wx.ALL | wx.CENTER, 8)

        btn_status = wx.Button(panel, label="📋 Acompanhar Meus Interesses", size=(300, 40))
        vbox.Add(btn_status, 0, wx.ALL | wx.CENTER, 8)

        btn_ong = wx.Button(panel, label="🔒 Acesso ONG / Protetor", size=(300, 40))
        vbox.Add(btn_ong, 0, wx.ALL | wx.CENTER, 8)

        panel.SetSizer(vbox)

        # Bind associa o evento de clique (EVT_BUTTON) aos métodos de troca de tela
        btn_adotar.Bind(wx.EVT_BUTTON, self.abrir_vitrine)
        btn_status.Bind(wx.EVT_BUTTON, self.abrir_consulta_status)
        btn_ong.Bind(wx.EVT_BUTTON, self.abrir_login_ong)

    def abrir_vitrine(self, event):
        vitrine = TelaVitrineAdocao(None)
        vitrine.Show()
        self.Close()

    def abrir_consulta_status(self, event):
        consulta = TelaConsultaStatus(None)
        consulta.Show()
        self.Close()

    def abrir_login_ong(self, event):
        
        # Importação local evita importação circular entre telas_adotante.py e telas_ong.py
        from views.telas_ong import TelaLoginONG
        login = TelaLoginONG(None)
        login.Show()
        self.Close()


class TelaVitrineAdocao(wx.Frame):
    """"Tela 2: Vitrine estilo Tinder (Exibe um animal disponível por vez)"""
    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        self.SetTitle("AdotaPL - Encontre seu novo amigo")
        self.SetSize((460, 600))

        # Consulta no MySQL apenas animais com status "Disponível" (pets adotados não aparecem)
        self.session = SessionLocal()
        self.animais_disponiveis = self.session.query(Animal).filter_by(status="Disponível").all()
        self.indice_atual = 0 # Controla qual animal da lista está sendo exibido

        self._construir_interface()
        self.exibir_animal_atual()
        self.Centre()

    def _construir_interface(self):
        panel = wx.Panel(self)
        vbox = wx.BoxSizer(wx.VERTICAL)

        # Barra superior com botão Voltar
        hbox_topo = wx.BoxSizer(wx.HORIZONTAL)
        btn_voltar = wx.Button(panel, label="← Menu Inicial")
        hbox_topo.Add(btn_voltar, 0, wx.ALL, 10)
        vbox.Add(hbox_topo, 0, wx.EXPAND)

        # Componente que exibe a fotografia do pet
        self.bmp_foto = wx.StaticBitmap(panel, size=(320, 230))
        vbox.Add(self.bmp_foto, 0, wx.ALL | wx.CENTER, 10)

        # Nome e Detalhes
        self.lbl_nome = wx.StaticText(panel, label="")
        self.lbl_nome.SetFont(wx.Font(16, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
        vbox.Add(self.lbl_nome, 0, wx.LEFT | wx.RIGHT | wx.TOP, 15)

        self.lbl_info = wx.StaticText(panel, label="")
        vbox.Add(self.lbl_info, 0, wx.LEFT | wx.RIGHT | wx.TOP, 5)

        self.txt_descricao = wx.TextCtrl(panel, style=wx.TE_MULTILINE | wx.TE_READONLY, size=(-1, 80))
        vbox.Add(self.txt_descricao, 0, wx.EXPAND | wx.ALL, 15)

        # Botões estilo Tinder
        hbox_botoes = wx.BoxSizer(wx.HORIZONTAL)
        self.btn_pular = wx.Button(panel, label="✖ Próximo", size=(-1, 40))
        self.btn_match = wx.Button(panel, label="❤ Tenho Interesse!", size=(-1, 40))
        self.btn_match.SetBackgroundColour(wx.Colour(46, 160, 67))
        self.btn_match.SetForegroundColour(wx.WHITE)

        hbox_botoes.Add(self.btn_pular, 1, wx.RIGHT | wx.EXPAND, 10)
        hbox_botoes.Add(self.btn_match, 1, wx.LEFT | wx.EXPAND, 10)
        vbox.Add(hbox_botoes, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 15)

        panel.SetSizer(vbox)

        # Eventos
        btn_voltar.Bind(wx.EVT_BUTTON, self.on_voltar)
        self.btn_pular.Bind(wx.EVT_BUTTON, self.on_proximo)
        self.btn_match.Bind(wx.EVT_BUTTON, self.on_interesse)

    def exibir_animal_atual(self):
        
        """Atualiza os textos e redimensiona a foto do pet atual na tela."""
        if not self.animais_disponiveis:
            self.lbl_nome.SetLabel("Nenhum animal disponível no momento.")
            self.lbl_info.SetLabel("")
            self.txt_descricao.SetValue("")
            self.btn_pular.Disable()
            self.btn_match.Disable()
            return

        animal = self.animais_disponiveis[self.indice_atual]
        self.lbl_nome.SetLabel(f"{animal.nome} ({animal.especie})")
        castrado_txt = "Sim" if animal.castrado else "Não"
        self.lbl_info.SetLabel(f"Porte: {animal.porte} | Idade: {animal.idade_aprox} | Castrado: {castrado_txt}")
        self.txt_descricao.SetValue(animal.descricao or "Sem descrição adicional.")

        # Resolve o caminho absoluto da foto a partir da pasta raiz do projeto
        raiz_projeto = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        caminho_completo = os.path.join(raiz_projeto, animal.caminho_foto) if animal.caminho_foto else ""

        if caminho_completo and os.path.exists(caminho_completo):
            img = wx.Image(caminho_completo, wx.BITMAP_TYPE_ANY)
            
            # Cálculo de proporção (aspect ratio) para ajustar a foto sem distorcer
            largura_max, altura_max = 320, 230
            largura_orig, altura_orig = img.GetWidth(), img.GetHeight()
            proporcao = min(largura_max / largura_orig, altura_max / altura_orig)
            
            nova_largura = int(largura_orig * proporcao)
            nova_altura = int(altura_orig * proporcao)
            
            img = img.Scale(nova_largura, nova_altura, wx.IMAGE_QUALITY_HIGH)
            self.bmp_foto.SetBitmap(wx.Bitmap(img))
        else:
            # Placeholder cinza caso o arquivo de imagem não seja encontrado
            img_vazia = wx.Image(320, 230)
            img_vazia.Replace(0, 0, 0, 215, 215, 215)
            self.bmp_foto.SetBitmap(wx.Bitmap(img_vazia))

        self.Layout()

    def on_voltar(self, event):
        self.session.close()
        inicio = TelaInicial(None)
        inicio.Show()
        self.Close()

    def on_proximo(self, event):
        # Operador módulo (%) faz a vitrine girar em loop infinito ao chegar no último pet
        self.indice_atual = (self.indice_atual + 1) % len(self.animais_disponiveis)
        self.exibir_animal_atual()

    def on_interesse(self, event):
        animal_selecionado = self.animais_disponiveis[self.indice_atual]
        # Abre a Tela 3 como janela modal (bloqueia a vitrine até concluir o formulário)
        form = TelaFormularioInteresse(self, animal=animal_selecionado)
        form.ShowModal()
        form.Destroy()


class TelaFormularioInteresse(wx.Dialog):
    """Tela 3: Cadastro do Adotante e Registro do Match no MySQL"""
    def __init__(self, parent, animal):
        super().__init__(parent, title=f"Manifestar Interesse - {animal.nome}", size=(440, 480))
        self.animal = animal
        self._construir_interface()
        self.Centre()

    def _construir_interface(self):
        panel = wx.Panel(self)
        vbox = wx.BoxSizer(wx.VERTICAL)

        lbl_info = wx.StaticText(
            panel,
            label=f"Preencha seus dados para que a ONG entre em contato sobre {self.animal.nome}:"
        )
        lbl_info.Wrap(400)
        vbox.Add(lbl_info, 0, wx.ALL, 15)

        # FlexGridSizer alinha rótulos à esquerda e caixas de texto expansíveis à direita
        grid = wx.FlexGridSizer(cols=2, vgap=12, hgap=10)
        grid.AddGrowableCol(1, 1)

        # Campos do formulário
        grid.Add(wx.StaticText(panel, label="Nome Completo:*"), 0, wx.ALIGN_CENTER_VERTICAL)
        self.txt_nome = wx.TextCtrl(panel)
        grid.Add(self.txt_nome, 1, wx.EXPAND)

        grid.Add(wx.StaticText(panel, label="CPF:*"), 0, wx.ALIGN_CENTER_VERTICAL)
        self.txt_cpf = wx.TextCtrl(panel)
        grid.Add(self.txt_cpf, 1, wx.EXPAND)

        grid.Add(wx.StaticText(panel, label="WhatsApp:*"), 0, wx.ALIGN_CENTER_VERTICAL)
        self.txt_whatsapp = wx.TextCtrl(panel)
        grid.Add(self.txt_whatsapp, 1, wx.EXPAND)

        grid.Add(wx.StaticText(panel, label="Bairro (Pontes e Lacerda):*"), 0, wx.ALIGN_CENTER_VERTICAL)
        bairros_pl = [
            "Centro", "Jardim Morada da Serra", "Jardim Bela Vista",
            "Jardim Novo Horizonte", "Vila Guaporé", "Jardim União", "Jardim Primavera",
            "Jardim das Palmeiras", "Vila São José", "Jardim América", "Outro / Zona Rural"
        ]
        self.cb_bairro = wx.ComboBox(panel, choices=bairros_pl, style=wx.CB_DROPDOWN)
        grid.Add(self.cb_bairro, 1, wx.EXPAND)

        grid.Add(wx.StaticText(panel, label="Tipo de Moradia:*"), 0, wx.ALIGN_CENTER_VERTICAL)
        moradias = ["Casa com muro/grade", "Casa sem muro", "Apartamento", "Chácara / Sítio"]
        self.cb_moradia = wx.Choice(panel, choices=moradias)
        self.cb_moradia.SetSelection(0)
        grid.Add(self.cb_moradia, 1, wx.EXPAND)

        grid.Add(wx.StaticText(panel, label="Outros animais em casa?"), 0, wx.ALIGN_CENTER_VERTICAL)
        self.chk_outros = wx.CheckBox(panel, label="Sim, já possuo outros pets")
        grid.Add(self.chk_outros, 1, wx.EXPAND)

        vbox.Add(grid, 1, wx.EXPAND | wx.LEFT | wx.RIGHT, 15)

        # Botões
        hbox_btn = wx.BoxSizer(wx.HORIZONTAL)
        btn_cancelar = wx.Button(panel, label="Cancelar")
        btn_enviar = wx.Button(panel, label="Confirmar Interesse")
        btn_enviar.SetBackgroundColour(wx.Colour(46, 160, 67))
        btn_enviar.SetForegroundColour(wx.WHITE)

        hbox_btn.Add(btn_cancelar, 1, wx.RIGHT, 10)
        hbox_btn.Add(btn_enviar, 1, wx.LEFT, 10)
        vbox.Add(hbox_btn, 0, wx.EXPAND | wx.ALL, 15)

        panel.SetSizer(vbox)

        btn_cancelar.Bind(wx.EVT_BUTTON, lambda e: self.EndModal(wx.ID_CANCEL))
        btn_enviar.Bind(wx.EVT_BUTTON, self.salvar_interesse)

    def salvar_interesse(self, event):
        nome = self.txt_nome.GetValue().strip()
        cpf = self.txt_cpf.GetValue().strip()
        whatsapp = self.txt_whatsapp.GetValue().strip()
        bairro = self.cb_bairro.GetValue().strip()
        moradia = self.cb_moradia.GetStringSelection()
        outros = self.chk_outros.GetValue()

        # Validação de campos obrigatórios antes de abrir transação no banco
        if not nome or not cpf or not whatsapp or not bairro:
            wx.MessageBox("Preencha todos os campos obrigatórios (*).", "Atenção", wx.OK | wx.ICON_WARNING)
            return

        session = SessionLocal()
        try:
            # 1. Reaproveitamento de adotante: busca pelo CPF (UNIQUE) antes de inserir
            adotante = session.query(Adotante).filter_by(cpf=cpf).first()
            if not adotante:
                adotante = Adotante(
                    nome_completo=nome,
                    cpf=cpf,
                    whatsapp=whatsapp,
                    bairro=bairro,
                    tipo_moradia=moradia,
                    possui_outros_animais=outros
                )
                session.add(adotante)
                session.flush()  # Sincroniza com o MySQL para gerar o adotante.id antes do commit
            else:
                # Atualiza os dados de contato caso o adotante já tenha cadastro anterior
                adotante.whatsapp = whatsapp
                adotante.bairro = bairro
                adotante.tipo_moradia = moradia
                adotante.possui_outros_animais = outros

            # 2. Regra de integridade: impede que a mesma pessoa envie 2 pedidos para o MESMO pet
            ja_existe = session.query(InteresseAdocao).filter_by(
                animal_id=self.animal.id,
                adotante_id=adotante.id
            ).first()

            if ja_existe:
                wx.MessageBox(
                    f"Você já registrou interesse em {self.animal.nome}! Status atual: {ja_existe.status_triagem}.",
                    "Aviso",
                    wx.OK | wx.ICON_INFORMATION
                )
                self.EndModal(wx.ID_OK)
                return

            # 3. Cria o vínculo na tabela associativa (permite adotar vários animais diferentes)
            novo_interesse = InteresseAdocao(
                animal_id=self.animal.id,
                adotante_id=adotante.id,
                status_triagem="Pendente"
            )
            session.add(novo_interesse)
            session.commit()

            wx.MessageBox(
                f"Match registrado com sucesso!\nA ONG responsável entrará em contato pelo WhatsApp {whatsapp}.",
                "Sucesso!",
                wx.OK | wx.ICON_INFORMATION
            )
            self.EndModal(wx.ID_OK)

        except Exception as erro:
            session.rollback() # Desfaz alterações parciais em caso de falha
            wx.MessageBox(f"Erro ao salvar no banco de dados:\n{erro}", "Erro", wx.OK | wx.ICON_ERROR)
        finally:
            session.close()
            
class TelaConsultaStatus(wx.Frame):
    """Tela 4: Adotante acompanha o andamento dos seus pedidos pelo CPF"""
    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        self.SetTitle("AdotaPL - Meus Interesses de Adoção")
        self.SetSize((560, 400))
        self._construir_interface()
        self.Centre()

    def _construir_interface(self):
        panel = wx.Panel(self)
        vbox = wx.BoxSizer(wx.VERTICAL)

        btn_voltar = wx.Button(panel, label="← Menu Inicial")
        vbox.Add(btn_voltar, 0, wx.ALL, 10)

        hbox_busca = wx.BoxSizer(wx.HORIZONTAL)
        hbox_busca.Add(wx.StaticText(panel, label="Digite seu CPF:"), 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 8)
        self.txt_cpf = wx.TextCtrl(panel)
        btn_buscar = wx.Button(panel, label="Consultar")
        hbox_busca.Add(self.txt_cpf, 1, wx.RIGHT, 8)
        hbox_busca.Add(btn_buscar, 0)
        vbox.Add(hbox_busca, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 12)

        # ListCtrl exibe os resultados em formato de grade/tabela
        self.lista = wx.ListCtrl(panel, style=wx.LC_REPORT | wx.BORDER_SUNKEN)
        self.lista.InsertColumn(0, "Animal", width=130)
        self.lista.InsertColumn(1, "Espécie", width=90)
        self.lista.InsertColumn(2, "Data do Interesse", width=140)
        self.lista.InsertColumn(3, "Status da Triagem", width=150)
        vbox.Add(self.lista, 1, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 12)

        panel.SetSizer(vbox)

        btn_voltar.Bind(wx.EVT_BUTTON, self.on_voltar)
        btn_buscar.Bind(wx.EVT_BUTTON, self.buscar_pedidos)

    def buscar_pedidos(self, event):
        cpf = self.txt_cpf.GetValue().strip()
        if not cpf:
            wx.MessageBox("Informe o CPF cadastrado.", "Aviso", wx.OK | wx.ICON_WARNING)
            return

        self.lista.DeleteAllItems()
        session = SessionLocal()
        # Busca o adotante e navega automaticamente pelos seus interesses via ORM (adotante.interesses)
        adotante = session.query(Adotante).filter_by(cpf=cpf).first()

        if not adotante or not adotante.interesses:
            wx.MessageBox("Nenhum pedido encontrado para este CPF.", "Consulta", wx.OK | wx.ICON_INFORMATION)
            session.close()
            return

        for item in adotante.interesses:
            idx = self.lista.InsertItem(self.lista.GetItemCount(), item.animal.nome)
            self.lista.SetItem(idx, 1, item.animal.especie)
            self.lista.SetItem(idx, 2, item.data_manifestacao.strftime("%d/%m/%Y %H:%M"))
            self.lista.SetItem(idx, 3, item.status_triagem)

        session.close()

    def on_voltar(self, event):
        inicio = TelaInicial(None)
        inicio.Show()
        self.Close()