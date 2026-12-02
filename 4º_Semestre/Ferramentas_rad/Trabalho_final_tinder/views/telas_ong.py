import os
import shutil
import wx
from model.database import SessionLocal, ONG, Animal, InteresseAdocao


class TelaLoginONG(wx.Frame):
    """Tela 5: Autenticação de ONGs e Protetores"""
    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        self.SetTitle("AdotaPL - Acesso Restrito (ONG / Protetor)")
        self.SetSize((400, 310))
        self._construir_interface()
        self.Centre()

    def _construir_interface(self):
        panel = wx.Panel(self)
        vbox = wx.BoxSizer(wx.VERTICAL)

        btn_voltar = wx.Button(panel, label="← Menu Inicial")
        vbox.Add(btn_voltar, 0, wx.ALL, 10)

        lbl_titulo = wx.StaticText(panel, label="🔒 Login Institucional")
        lbl_titulo.SetFont(wx.Font(14, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
        vbox.Add(lbl_titulo, 0, wx.CENTER | wx.BOTTOM, 15)

        grid = wx.FlexGridSizer(cols=2, vgap=10, hgap=10)
        grid.AddGrowableCol(1, 1)

        grid.Add(wx.StaticText(panel, label="E-mail:"), 0, wx.ALIGN_CENTER_VERTICAL)
        self.txt_email = wx.TextCtrl(panel, value="contato@protetorespl.org")
        grid.Add(self.txt_email, 1, wx.EXPAND)

        grid.Add(wx.StaticText(panel, label="Senha:"), 0, wx.ALIGN_CENTER_VERTICAL)
        # Estilo wx.TE_PASSWORD oculta os caracteres digitados
        self.txt_senha = wx.TextCtrl(panel, value="123", style=wx.TE_PASSWORD)
        grid.Add(self.txt_senha, 1, wx.EXPAND)

        vbox.Add(grid, 0, wx.EXPAND | wx.LEFT | wx.RIGHT, 25)

        btn_entrar = wx.Button(panel, label="Entrar no Painel", size=(-1, 40))
        btn_entrar.SetBackgroundColour(wx.Colour(33, 115, 70))
        btn_entrar.SetForegroundColour(wx.WHITE)
        vbox.Add(btn_entrar, 0, wx.EXPAND | wx.ALL, 25)

        panel.SetSizer(vbox)

        btn_voltar.Bind(wx.EVT_BUTTON, self.on_voltar)
        btn_entrar.Bind(wx.EVT_BUTTON, self.on_login)

    def on_voltar(self, event):
        from views.telas_adotante import TelaInicial
        inicio = TelaInicial(None)
        inicio.Show()
        self.Close()

    def on_login(self, event):
        email = self.txt_email.GetValue().strip()
        senha = self.txt_senha.GetValue().strip()

        session = SessionLocal()
        # Autentica consultando e-mail e senha na tabela 'ongs'
        ong = session.query(ONG).filter_by(email=email, senha=senha).first()
        session.close()

        if ong:
            # Envia ong_id para o painel controlar níveis de permissão (Admin vs Voluntário)
            painel = TelaPainelONG(None, ong_id=ong.id, ong_nome=ong.nome_instituicao)
            painel.Show()
            self.Close()
        else:
            wx.MessageBox("E-mail ou senha inválidos.", "Falha no Login", wx.OK | wx.ICON_ERROR)


class TelaPainelONG(wx.Frame):
    """Tela 6: Gestão de Matches e Triagem de Adoções"""
    def __init__(self, parent, ong_id, ong_nome):
        super().__init__(parent, title=f"Painel da ONG - {ong_nome}", size=(780, 480))
        self.ong_id = ong_id
        self.ong_nome = ong_nome
        self._construir_interface()
        self.carregar_interesses()
        self.Centre()

    def _construir_interface(self):
        panel = wx.Panel(self)
        vbox = wx.BoxSizer(wx.VERTICAL)

        # Topo com navegação
        hbox_topo = wx.BoxSizer(wx.HORIZONTAL)
        btn_sair = wx.Button(panel, label="← Sair (Menu Inicial)")
        btn_novo_animal = wx.Button(panel, label="+ Cadastrar Novo Animal")
        btn_novo_animal.SetBackgroundColour(wx.Colour(0, 120, 215))
        btn_novo_animal.SetForegroundColour(wx.WHITE)

        hbox_topo.Add(btn_sair, 0, wx.RIGHT, 10)
        hbox_topo.AddStretchSpacer()

        # CONTROLE DE ACESSO (RBAC): Apenas a administradora principal (ID 1)
        # visualiza e acessa o cadastro de novos voluntários.
        if self.ong_id == 1:
            btn_novo_voluntario = wx.Button(panel, label="+ Novo Voluntário")
            btn_novo_voluntario.Bind(wx.EVT_BUTTON, self.on_abrir_cadastro_voluntario)
            hbox_topo.Add(btn_novo_voluntario, 0, wx.RIGHT, 10)

        hbox_topo.Add(btn_novo_animal, 0)
        vbox.Add(hbox_topo, 0, wx.EXPAND | wx.ALL, 12)

        lbl_sub = wx.StaticText(panel, label="Interesses de Adoção Recebidos (Selecione uma linha para avaliar):")
        lbl_sub.SetFont(wx.Font(11, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
        vbox.Add(lbl_sub, 0, wx.LEFT | wx.BOTTOM, 12)

        # Tabela (ListCtrl) com seleção única (LC_SINGLE_SEL)
        self.lista = wx.ListCtrl(panel, style=wx.LC_REPORT | wx.BORDER_SUNKEN | wx.LC_SINGLE_SEL)
        self.lista.InsertColumn(0, "ID", width=45)
        self.lista.InsertColumn(1, "Animal", width=110)
        self.lista.InsertColumn(2, "Adotante", width=160)
        self.lista.InsertColumn(3, "WhatsApp", width=115)
        self.lista.InsertColumn(4, "Bairro / Moradia", width=190)
        self.lista.InsertColumn(5, "Status", width=110)
        vbox.Add(self.lista, 1, wx.EXPAND | wx.LEFT | wx.RIGHT, 12)

        # Botões de Ação
        hbox_acoes = wx.BoxSizer(wx.HORIZONTAL)
        btn_aprovar = wx.Button(panel, label="✔ Aprovar Adoção", size=(-1, 38))
        btn_aprovar.SetBackgroundColour(wx.Colour(46, 160, 67))
        btn_aprovar.SetForegroundColour(wx.WHITE)

        btn_recusar = wx.Button(panel, label="✖ Recusar Pedido", size=(-1, 38))
        btn_atualizar = wx.Button(panel, label="↻ Atualizar Lista", size=(-1, 38))

        hbox_acoes.Add(btn_aprovar, 1, wx.RIGHT, 10)
        hbox_acoes.Add(btn_recusar, 1, wx.RIGHT, 10)
        hbox_acoes.Add(btn_atualizar, 0)
        vbox.Add(hbox_acoes, 0, wx.EXPAND | wx.ALL, 12)

        panel.SetSizer(vbox)

        # Eventos
        btn_sair.Bind(wx.EVT_BUTTON, self.on_sair)
        btn_novo_animal.Bind(wx.EVT_BUTTON, self.on_abrir_cadastro_animal)
        btn_aprovar.Bind(wx.EVT_BUTTON, lambda e: self.alterar_status("Aprovado"))
        btn_recusar.Bind(wx.EVT_BUTTON, lambda e: self.alterar_status("Recusado"))
        btn_atualizar.Bind(wx.EVT_BUTTON, lambda e: self.carregar_interesses())

    def carregar_interesses(self):
        """Busca todos os pedidos de adoção e preenche a tabela visual."""
        self.lista.DeleteAllItems()
        session = SessionLocal()
        interesses = session.query(InteresseAdocao).all()

        for item in interesses:
            idx = self.lista.InsertItem(self.lista.GetItemCount(), str(item.id))
            self.lista.SetItem(idx, 1, item.animal.nome)
            self.lista.SetItem(idx, 2, item.adotante.nome_completo)
            self.lista.SetItem(idx, 3, item.adotante.whatsapp)
            self.lista.SetItem(idx, 4, f"{item.adotante.bairro} ({item.adotante.tipo_moradia})")
            self.lista.SetItem(idx, 5, item.status_triagem)

        session.close()

    def alterar_status(self, novo_status):
        """Atualiza o status da triagem e sincroniza automaticamente a disponibilidade do animal."""
        selecionado = self.lista.GetFirstSelected()
        if selecionado == -1:
            wx.MessageBox("Selecione um pedido na tabela primeiro.", "Aviso", wx.OK | wx.ICON_WARNING)
            return

        interesse_id = int(self.lista.GetItemText(selecionado))
        session = SessionLocal()
        try:
            interesse = session.query(InteresseAdocao).get(interesse_id)

            if interesse:
                interesse.status_triagem = novo_status
                # Regra de negócio 1: Ao aprovar, o pet muda para "Adotado" e sai da vitrine públic
                if novo_status == "Aprovado":
                    interesse.animal.status = "Adotado"
                    
                # Regra de negócio 2: Ao recusar, devolve o pet para "Disponível"
                # apenas se não existir outro pedido aprovado para o mesmo animal    
                elif novo_status == "Recusado":
                    # Só volta a ficar Disponível se não houver outro pedido Aprovado para o mesmo pet
                    outro_aprovado = (
                        session.query(InteresseAdocao)
                        .filter(
                            InteresseAdocao.animal_id == interesse.animal_id,
                            InteresseAdocao.id != interesse.id,
                            InteresseAdocao.status_triagem == "Aprovado",
                        )
                        .first()
                    )
                    if not outro_aprovado:
                        interesse.animal.status = "Disponivel"

                session.commit()
                wx.MessageBox(f"Status alterado para '{novo_status}' com sucesso!", "Atualizado", wx.OK | wx.ICON_INFORMATION)
        except Exception as erro:
            session.rollback()
            wx.MessageBox(f"Erro ao alterar status:\n{erro}", "Erro", wx.OK | wx.ICON_ERROR)
        finally:
            session.close()

        self.carregar_interesses()

    def on_abrir_cadastro_animal(self, event):
        dlg = TelaCadastroAnimal(self, ong_id=self.ong_id)
        dlg.ShowModal()
        dlg.Destroy()

    def on_abrir_cadastro_voluntario(self, event):
        dlg = TelaCadastroVoluntario(self, nome_instituicao=self.ong_nome)
        dlg.ShowModal()
        dlg.Destroy()

    def on_sair(self, event):
        from views.telas_adotante import TelaInicial
        inicio = TelaInicial(None)
        inicio.Show()
        self.Close()


class TelaCadastroAnimal(wx.Dialog):
    """Tela 7: Cadastro de Animais Resgatados com Upload de Foto"""
    def __init__(self, parent, ong_id):
        super().__init__(parent, title="Cadastrar Animal para Adoção", size=(460, 480))
        self.ong_id = ong_id
        self.caminho_foto_origem = ""
        self._construir_interface()
        self.Centre()

    def _construir_interface(self):
        panel = wx.Panel(self)
        vbox = wx.BoxSizer(wx.VERTICAL)

        grid = wx.FlexGridSizer(cols=2, vgap=10, hgap=10)
        grid.AddGrowableCol(1, 1)

        grid.Add(wx.StaticText(panel, label="Nome do Animal:*"), 0, wx.ALIGN_CENTER_VERTICAL)
        self.txt_nome = wx.TextCtrl(panel)
        grid.Add(self.txt_nome, 1, wx.EXPAND)

        grid.Add(wx.StaticText(panel, label="Espécie:*"), 0, wx.ALIGN_CENTER_VERTICAL)
        self.cb_especie = wx.Choice(panel, choices=["Cão", "Gato", "Outro"])
        self.cb_especie.SetSelection(0)
        grid.Add(self.cb_especie, 1, wx.EXPAND)

        grid.Add(wx.StaticText(panel, label="Porte:*"), 0, wx.ALIGN_CENTER_VERTICAL)
        self.cb_porte = wx.Choice(panel, choices=["Pequeno", "Médio", "Grande"])
        self.cb_porte.SetSelection(1)
        grid.Add(self.cb_porte, 1, wx.EXPAND)

        grid.Add(wx.StaticText(panel, label="Idade Aproximada:*"), 0, wx.ALIGN_CENTER_VERTICAL)
        self.txt_idade = wx.TextCtrl(panel, value="1 ano")
        grid.Add(self.txt_idade, 1, wx.EXPAND)

        grid.Add(wx.StaticText(panel, label="Castrado?"), 0, wx.ALIGN_CENTER_VERTICAL)
        self.chk_castrado = wx.CheckBox(panel, label="Sim, já é castrado")
        grid.Add(self.chk_castrado, 1, wx.EXPAND)

        grid.Add(wx.StaticText(panel, label="Foto do Animal:"), 0, wx.ALIGN_CENTER_VERTICAL)
        hbox_foto = wx.BoxSizer(wx.HORIZONTAL)
        btn_foto = wx.Button(panel, label="Selecionar Imagem...")
        self.lbl_foto = wx.StaticText(panel, label="Nenhuma selecionada")
        hbox_foto.Add(btn_foto, 0, wx.RIGHT, 8)
        hbox_foto.Add(self.lbl_foto, 1, wx.ALIGN_CENTER_VERTICAL)
        grid.Add(hbox_foto, 1, wx.EXPAND)

        vbox.Add(grid, 0, wx.EXPAND | wx.ALL, 15)

        vbox.Add(wx.StaticText(panel, label="História / Temperamento:"), 0, wx.LEFT | wx.RIGHT, 15)
        self.txt_desc = wx.TextCtrl(panel, style=wx.TE_MULTILINE, size=(-1, 90))
        vbox.Add(self.txt_desc, 1, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 15)

        hbox_btn = wx.BoxSizer(wx.HORIZONTAL)
        btn_cancelar = wx.Button(panel, label="Cancelar")
        btn_salvar = wx.Button(panel, label="Salvar Animal")
        btn_salvar.SetBackgroundColour(wx.Colour(46, 160, 67))
        btn_salvar.SetForegroundColour(wx.WHITE)

        hbox_btn.Add(btn_cancelar, 1, wx.RIGHT, 10)
        hbox_btn.Add(btn_salvar, 1, wx.LEFT, 10)
        vbox.Add(hbox_btn, 0, wx.EXPAND | wx.ALL, 15)

        panel.SetSizer(vbox)

        btn_foto.Bind(wx.EVT_BUTTON, self.selecionar_foto)
        btn_cancelar.Bind(wx.EVT_BUTTON, lambda e: self.EndModal(wx.ID_CANCEL))
        btn_salvar.Bind(wx.EVT_BUTTON, self.salvar_animal)

    def selecionar_foto(self, event):
        """Abre a caixa de diálogo nativa do sistema operacional para escolher imagens."""
        with wx.FileDialog(
            self, "Escolher foto do animal",
            wildcard="Imagens (*.jpg;*.jpeg;*.png)|*.jpg;*.jpeg;*.png",
            style=wx.FD_OPEN | wx.FD_FILE_MUST_EXIST
        ) as dlg:
            if dlg.ShowModal() == wx.ID_OK:
                self.caminho_foto_origem = dlg.GetPath()
                self.lbl_foto.SetLabel(os.path.basename(self.caminho_foto_origem))

    def salvar_animal(self, event):
        nome = self.txt_nome.GetValue().strip()
        idade = self.txt_idade.GetValue().strip()
        if not nome or not idade:
            wx.MessageBox("Informe o nome e a idade aproximada.", "Atenção", wx.OK | wx.ICON_WARNING)
            return

        caminho_final = ""
        # Copia o arquivo físico da imagem para dentro do repositório (assets/fotos_animais)
        # e grava apenas o caminho relativo no MySQL (evitando arquivos BLOB pesados no banco)
        if self.caminho_foto_origem:
            pasta_destino = os.path.join("assets", "fotos_animais")
            os.makedirs(pasta_destino, exist_ok=True)
            nome_arquivo = os.path.basename(self.caminho_foto_origem)
            caminho_final = os.path.join(pasta_destino, nome_arquivo)
            shutil.copy(self.caminho_foto_origem, caminho_final)

        session = SessionLocal()
        try:
            novo = Animal(
                ong_id=self.ong_id,
                nome=nome,
                especie=self.cb_especie.GetStringSelection(),
                porte=self.cb_porte.GetStringSelection(),
                idade_aprox=idade,
                castrado=self.chk_castrado.GetValue(),
                descricao=self.txt_desc.GetValue().strip(),
                caminho_foto=caminho_final,
                status="Disponível"
            )
            session.add(novo)
            session.commit()
            wx.MessageBox(f"{nome} cadastrado na vitrine com sucesso!", "Sucesso", wx.OK | wx.ICON_INFORMATION)
            self.EndModal(wx.ID_OK)
        except Exception as erro:
            session.rollback()
            wx.MessageBox(f"Erro ao cadastrar animal:\n{erro}", "Erro", wx.OK | wx.ICON_ERROR)
        finally:
            session.close()
            
class TelaCadastroVoluntario(wx.Dialog):
    """Tela 8: Cadastro de Novo Voluntário (Restrito à Administradora Maria Silva)"""
    def __init__(self, parent, nome_instituicao):
        super().__init__(parent, title="Cadastrar Novo Voluntário", size=(420, 340))
        self.nome_instituicao = nome_instituicao
        self._construir_interface()
        self.Centre()

    def _construir_interface(self):
        panel = wx.Panel(self)
        vbox = wx.BoxSizer(wx.VERTICAL)

        lbl_titulo = wx.StaticText(panel, label="Novo Membro da Equipe")
        lbl_titulo.SetFont(wx.Font(13, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
        vbox.Add(lbl_titulo, 0, wx.CENTER | wx.ALL, 15)

        grid = wx.FlexGridSizer(cols=2, vgap=10, hgap=10)
        grid.AddGrowableCol(1, 1)

        grid.Add(wx.StaticText(panel, label="Instituição:"), 0, wx.ALIGN_CENTER_VERTICAL)
        self.txt_instituicao = wx.TextCtrl(panel, value=self.nome_instituicao)
        grid.Add(self.txt_instituicao, 1, wx.EXPAND)

        grid.Add(wx.StaticText(panel, label="Nome do Voluntário:*"), 0, wx.ALIGN_CENTER_VERTICAL)
        self.txt_responsavel = wx.TextCtrl(panel)
        grid.Add(self.txt_responsavel, 1, wx.EXPAND)

        grid.Add(wx.StaticText(panel, label="Telefone:*"), 0, wx.ALIGN_CENTER_VERTICAL)
        self.txt_telefone = wx.TextCtrl(panel)
        grid.Add(self.txt_telefone, 1, wx.EXPAND)

        grid.Add(wx.StaticText(panel, label="E-mail de Login:*"), 0, wx.ALIGN_CENTER_VERTICAL)
        self.txt_email = wx.TextCtrl(panel)
        grid.Add(self.txt_email, 1, wx.EXPAND)

        grid.Add(wx.StaticText(panel, label="Senha:*"), 0, wx.ALIGN_CENTER_VERTICAL)
        self.txt_senha = wx.TextCtrl(panel, style=wx.TE_PASSWORD)
        grid.Add(self.txt_senha, 1, wx.EXPAND)

        vbox.Add(grid, 0, wx.EXPAND | wx.LEFT | wx.RIGHT, 20)

        hbox_btn = wx.BoxSizer(wx.HORIZONTAL)
        btn_cancelar = wx.Button(panel, label="Cancelar")
        btn_salvar = wx.Button(panel, label="Salvar Voluntário")
        btn_salvar.SetBackgroundColour(wx.Colour(46, 160, 67))
        btn_salvar.SetForegroundColour(wx.WHITE)

        hbox_btn.Add(btn_cancelar, 1, wx.RIGHT, 10)
        hbox_btn.Add(btn_salvar, 1, wx.LEFT, 10)
        vbox.Add(hbox_btn, 0, wx.EXPAND | wx.ALL, 20)

        panel.SetSizer(vbox)

        btn_cancelar.Bind(wx.EVT_BUTTON, lambda e: self.EndModal(wx.ID_CANCEL))
        btn_salvar.Bind(wx.EVT_BUTTON, self.salvar_voluntario)

    def salvar_voluntario(self, event):
        responsavel = self.txt_responsavel.GetValue().strip()
        email = self.txt_email.GetValue().strip()
        senha = self.txt_senha.GetValue().strip()

        if not responsavel or not email or not senha:
            wx.MessageBox("Preencha nome, e-mail e senha.", "Aviso", wx.OK | wx.ICON_WARNING)
            return

        session = SessionLocal()
        try:
            # Verifica unicidade do e-mail antes de inserir
            existente = session.query(ONG).filter_by(email=email).first()
            if existente:
                wx.MessageBox("Já existe um voluntário cadastrado com este e-mail.", "Erro", wx.OK | wx.ICON_ERROR)
                return

            novo = ONG(
                nome_instituicao=self.txt_instituicao.GetValue().strip(),
                responsavel=responsavel,
                telefone=self.txt_telefone.GetValue().strip(),
                email=email,
                senha=senha
            )
            session.add(novo)
            session.commit()
            wx.MessageBox(f"Voluntário {responsavel} cadastrado com sucesso!", "Sucesso", wx.OK | wx.ICON_INFORMATION)
            self.EndModal(wx.ID_OK)
        except Exception as erro:
            session.rollback()
            wx.MessageBox(f"Erro ao cadastrar:\n{erro}", "Erro", wx.OK | wx.ICON_ERROR)
        finally:
            session.close()