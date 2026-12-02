import pymysql
from datetime import datetime
from sqlalchemy import (
    create_engine, Column, Integer, String, Boolean, Text, DateTime, ForeignKey
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

# String de conexão no formato: dialeto+driver://usuario:senha@host:porta/banco
# charset=utf8mb4 garante suporte completo a acentos e emojis no MySQL.
DATABASE_URL = "mysql+pymysql://root:10111997@localhost:3306/adocao_pl?charset=utf8mb4"

# Cria o motor de conexão com o banco (echo=False desativa o log de SQL bruto no terminal).
engine = create_engine(DATABASE_URL, echo=False)

# Fábrica de sessões: cada tela chama SessionLocal() para abrir uma transação segura.
SessionLocal = sessionmaker(bind=engine)

# Classe base do ORM: todas as classes que herdarem de Base viram tabelas relacionais.
Base = declarative_base()


# TABELA 1: ONGS / VOLUNTÁRIOS
class ONG(Base):
    __tablename__ = "ongs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nome_instituicao = Column(String(120), nullable=False)
    responsavel = Column(String(100), nullable=False)
    telefone = Column(String(20), nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    senha = Column(String(255), nullable=False)  # Em produção, use hash

    animais = relationship("Animal", back_populates="ong", cascade="all, delete-orphan")

# TABELA 2: ANIMAIS
class Animal(Base):
    __tablename__ = "animais"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ong_id = Column(Integer, ForeignKey("ongs.id"), nullable=False)
    nome = Column(String(80), nullable=False)
    especie = Column(String(30), nullable=False)  # Cão, Gato
    porte = Column(String(20), nullable=False)    # Pequeno, Médio, Grande
    idade_aprox = Column(String(40), nullable=False)
    castrado = Column(Boolean, default=False)
    descricao = Column(Text, nullable=True)
    caminho_foto = Column(String(255), nullable=True)
    status = Column(String(20), default="Disponível")  # Disponível, Adotado

    ong = relationship("ONG", back_populates="animais")
    interesses = relationship("InteresseAdocao", back_populates="animal")
    

# TABELA 3: ADOTANTES 
class Adotante(Base):
    __tablename__ = "adotantes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nome_completo = Column(String(120), nullable=False)
    cpf = Column(String(14), unique=True, nullable=False)
    whatsapp = Column(String(20), nullable=False)
    bairro = Column(String(80), nullable=False)  # Ex: Centro, Jardim Morada da Serra, etc.
    tipo_moradia = Column(String(50), nullable=False)  # Casa murada, Casa sem muro, Apartamento
    possui_outros_animais = Column(Boolean, default=False)

    interesses = relationship("InteresseAdocao", back_populates="adotante")


# TABELA 4: INTERESSES DE ADOÇÃO (ASSOCIATIVA N:N)
class InteresseAdocao(Base):
    __tablename__ = "interesses_adocao"

    id = Column(Integer, primary_key=True, autoincrement=True)
    animal_id = Column(Integer, ForeignKey("animais.id"), nullable=False)
    adotante_id = Column(Integer, ForeignKey("adotantes.id"), nullable=False)
    data_manifestacao = Column(DateTime, default=datetime.now)
    status_triagem = Column(String(30), default="Pendente")  # Pendente, Em Análise, Aprovado, Recusado
    observacoes_ong = Column(Text, nullable=True)

    animal = relationship("Animal", back_populates="interesses")
    adotante = relationship("Adotante", back_populates="interesses")


def inicializar_banco():
    """Cria o banco de dados, gera as tabelas via ORM e insere dados iniciais (seed)."""
    # 1. Conecta diretamente no servidor MySQL via PyMySQL para criar o schema se não existir
    conn = pymysql.connect(host="localhost", user="root", password="10111997", port=3306)
    with conn.cursor() as cursor:
        cursor.execute("CREATE DATABASE IF NOT EXISTS adocao_pl CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
    conn.close()

    # 2. Traduz as classes Python acima para tabelas reais no MySQL (CREATE TABLE IF NOT EXISTS)
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()

    # 3. População inicial (Seed): se não houver nenhuma ONG, cria a admin (ID=1) e animais de exemplo
    if not session.query(ONG).first():
        ong_teste = ONG(
            nome_instituicao="Protetores Independentes PL",
            responsavel="Maria Silva",
            telefone="(65) 99999-0000",
            email="contato@protetorespl.org",
            senha="123"
        )
        session.add(ong_teste)
        session.commit()

        animais_demo = [
            Animal(
                ong_id=ong_teste.id,
                nome="Caramelo",
                especie="Cão",
                porte="Médio",
                idade_aprox="2 anos",
                castrado=True,
                descricao="Muito dócil, resgatado próximo à BR-174. Ótimo para companhia.",
                caminho_foto=""
            ),
            Animal(
                ong_id=ong_teste.id,
                nome="Luna",
                especie="Gato",
                porte="Pequeno",
                idade_aprox="8 meses",
                castrado=True,
                descricao="Calma, vacinada e acostumada com caixa de areia.",
                caminho_foto="assets/fotos_animais/luna.jpg"
            )
        ]
        session.add_all(animais_demo)
        session.commit()
    
    # 4. Garante que o caminho das fotos dos animais de demonstração esteja atualizado    
    caramelo = session.query(Animal).filter_by(nome="Caramelo").first()
    if caramelo:
        caramelo.caminho_foto = "assets/fotos_animais/caramelo.jpg"

    luna = session.query(Animal).filter_by(nome="Luna").first()
    if luna:
        luna.caminho_foto = "assets/fotos_animais/luna.jpg"
        
    lasanha = session.query(Animal).filter_by(nome="Lasanha").first()
    if lasanha:
        lasanha.caminho_foto = "assets/fotos_animais/lasanha.jpg"

    session.commit()
    session.close()
