# 🐾 AdotaPL - Sistema de Adoção Responsável (Pontes e Lacerda - MT)

Aplicação desktop desenvolvida em Python (`wxPython` + `SQLAlchemy` + `MySQL`) para a disciplina de Ferramentas RAD (IFMT - Campus Pontes e Lacerda), conectando animais resgatados por ONGs e protetores locais a adotantes da cidade.

---

## 📋 Pré-requisitos
Antes de iniciar, certifique-se de ter instalado em seu computador:
* **Python 3.10 ou superior** (com o `pip` habilitado no PATH)
* **MySQL Server** e **MySQL Workbench** ativos localmente
* **Git** (para clonar o repositório)

---

## 🚀 Passo a Passo Completo: Da Instalação à Execução

### Passo 1: Clonar o repositório
Abra o terminal (Git Bash, PowerShell ou Prompt de Comando), navegue até a pasta onde deseja salvar o projeto e execute:

    git clone <COLE_AQUI_O_LINK_DO_REPOSITORIO>
    cd Trabalho_final_tinder

### Passo 2: Instalar as dependências do Python
Ainda no terminal, dentro da pasta raiz `Trabalho_final_tinder`, instale todas as bibliotecas necessárias usando o arquivo `requirements.txt`:

    pip install -r requirements.txt

*(Caso prefira instalar manualmente, rode: `pip install wxPython SQLAlchemy PyMySQL cryptography`)*

### Passo 3: Criar o Banco de Dados no MySQL
1. Abra o **MySQL Workbench** e conecte-se à sua instância local (`root`).
2. Abra uma nova aba de consulta (**Query**), digite o comando abaixo e clique no ícone de raio para executar:

    CREATE DATABASE adocao_pl;

3. **Importante:** Não é necessário criar tabelas nem inserir dados manualmente. O sistema cria todas as 4 tabelas (`ongs`, `animais`, `adotantes`, `interesses_adocao`) e cadastra a ONG administradora e os animais iniciais automaticamente na primeira vez que você rodar o código.

### Passo 4: Configurar a senha do MySQL no código
1. Abra a pasta do projeto no **VS Code** (ou outro editor de código).
2. Abra o arquivo `model/database.py`.
3. Localize a linha de conexão com o banco (`DATABASE_URL` ou `create_engine`) e ajuste o usuário e a senha conforme a configuração do seu MySQL Workbench:

    DATABASE_URL = "mysql+pymysql://root:SUA_SENHA_AQUI@localhost/adocao_pl"

*(Exemplo: se a senha do seu MySQL for `1234`, deixe `mysql+pymysql://root:1234@localhost/adocao_pl`. Se o seu usuário `root` não tiver senha, deixe `mysql+pymysql://root:@localhost/adocao_pl`).*
4. Salve o arquivo (`Ctrl + S`).

### Passo 5: Executar o sistema
Volte ao terminal, certifique-se de estar dentro da pasta `Trabalho_final_tinder` e execute o arquivo principal:

    python main.py

*(Caso esteja usando Git Bash ou Linux e o comando acima não funcione, utilize: `python3 main.py`).*

A janela do **Menu Principal** do AdotaPL será aberta na tela.

---

## 🔐 Credenciais para Testar a Área da ONG
Para acessar o painel administrativo (cadastrar animais, criar novos voluntários e aprovar/recusar adoções), clique em **Acesso ONG / Protetor** no menu inicial e utilize:
* **E-mail:** `contato@protetorespl.org`
* **Senha:** `123`

---

## 🖥️ Telas e Funcionalidades (8 Telas)

### Área Pública (Adotantes)
1. **Menu Inicial:** Tela de boas-vindas com navegação para a vitrine, acompanhamento de pedidos e login administrativo.
2. **Vitrine de Adoção (Match):** Exibição interativa dos animais disponíveis com foto, espécie, porte, idade, status de castração e histórico.
3. **Formulário de Interesse:** Registro do adotante (Nome completo, CPF, WhatsApp, Bairro, Tipo de moradia e posse de outros animais) vinculado ao pet selecionado.
4. **Acompanhamento de Adoções:** Consulta do status da solicitação (*Pendente*, *Aprovado* ou *Recusado*) através do CPF do adotante.

### Área Administrativa (ONG / Voluntários)
5. **Login da ONG:** Autenticação restrita para membros da equipe.
6. **Painel de Triagem:** Visualização de todas as solicitações de adoção recebidas, com botões para aprovar ou recusar cada pedido.
7. **Cadastro de Animais:** Formulário para inclusão de novos pets com seleção e redimensionamento automático de imagem.
8. **Cadastro de Voluntários (Acesso Exclusivo Admin):** Disponível apenas para a administradora principal cadastrar novos voluntários na equipe.

---

## 📁 Estrutura de Pastas do Projeto

    Trabalho_final_tinder/
    ├── assets/
    │   └── fotos_animais/      # Fotografias dos animais cadastrados
    ├── model/
    │   └── database.py         # Conexão MySQL, modelos ORM (SQLAlchemy) e seed inicial
    ├── views/
    │   ├── telas_adotante.py   # Telas públicas (Vitrine, Interesse e Consulta por CPF)
    │   └── telas_ong.py        # Telas administrativas (Login, Triagem, Animais e Voluntários)
    ├── main.py                 # Ponto de entrada da aplicação e Menu Principal
    ├── requirements.txt        # Lista de bibliotecas Python necessárias
    └── README.md               # Instruções de instalação e execução