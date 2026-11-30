import pymysql 

def inicializar_banco():
   
    conn = pymysql.connect(host="localhost", user="root", password="10111997", port=3306)
    with conn.cursor() as cursor:
        cursor.execute("CREATE DATABASE IF NOT EXISTS adocao_pl CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
    conn.close()

    Base.metadata.create_all(bind=engine)
    session = SessionLocal()

from datetime import datetime
from sqlalchemy import (
    create_engine, Column, Integer, String, Boolean, Text, DateTime, ForeignKey
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

# Ajuste usuário, senha e porta conforme o seu MySQL local
DATABASE_URL = "mysql+pymysql://root:10111997@localhost:3306/adocao_pl?charset=utf8mb4"

engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class ONG(Base):
    __tablename__ = "ongs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nome_instituicao = Column(String(120), nullable=False)
    responsavel = Column(String(100), nullable=False)
    telefone = Column(String(20), nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    senha = Column(String(255), nullable=False)  # Em produção, use hash

    animais = relationship("Animal", back_populates="ong", cascade="all, delete-orphan")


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
    
    conn = pymysql.connect(host="localhost", user="root", password="10111997", port=3306)
    with conn.cursor() as cursor:
        cursor.execute("CREATE DATABASE IF NOT EXISTS adocao_pl CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
    conn.close()

    Base.metadata.create_all(bind=engine)
    session = SessionLocal()

    # Cria uma ONG padrão e 2 animais caso o banco esteja vazio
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
