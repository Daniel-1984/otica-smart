import os
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = Path(os.getenv('DB_PATH', str(BASE_DIR / 'otica.db')))


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON;')
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute('''
    CREATE TABLE IF NOT EXISTS clientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        telefone TEXT,
        ultima_compra TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    cur.execute('''
    CREATE TABLE IF NOT EXISTS produtos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        quantidade INTEGER NOT NULL DEFAULT 0,
        preco REAL NOT NULL DEFAULT 0
    )
    ''')

    cur.execute('''
    CREATE TABLE IF NOT EXISTS vendas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente_id INTEGER NOT NULL,
        produto_id INTEGER NOT NULL,
        quantidade INTEGER NOT NULL,
        valor_total REAL NOT NULL,
        data_venda TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(cliente_id) REFERENCES clientes(id),
        FOREIGN KEY(produto_id) REFERENCES produtos(id)
    )
    ''')

    cur.execute('''
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        hashed_password TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'vendedor'
    )
    ''')

    # Migração: adiciona coluna role se não existir
    try:
        cur.execute("ALTER TABLE usuarios ADD COLUMN role TEXT NOT NULL DEFAULT 'vendedor'")
        conn.commit()
    except Exception:
        pass

    # Ordens de Serviço
    cur.execute('''
    CREATE TABLE IF NOT EXISTS ordens_servico (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente_id INTEGER,
        descricao TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'aberto',
        valor REAL NOT NULL DEFAULT 0,
        data_criacao TEXT DEFAULT CURRENT_TIMESTAMP,
        data_atualizacao TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(cliente_id) REFERENCES clientes(id)
    )
    ''')

    # Receitas ópticas
    cur.execute('''
    CREATE TABLE IF NOT EXISTS receitas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente_id INTEGER,
        od_esf REAL, od_cil REAL, od_eixo INTEGER,
        oe_esf REAL, oe_cil REAL, oe_eixo INTEGER,
        adicao REAL,
        dnp TEXT,
        observacao TEXT,
        data TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(cliente_id) REFERENCES clientes(id)
    )
    ''')

    # Controle de Caixa
    cur.execute('''
    CREATE TABLE IF NOT EXISTS caixa (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tipo TEXT NOT NULL,
        descricao TEXT NOT NULL,
        valor REAL NOT NULL,
        categoria TEXT,
        data TEXT DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Fornecedores
    cur.execute('''
    CREATE TABLE IF NOT EXISTS fornecedores (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        telefone TEXT,
        email TEXT,
        cnpj TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Agendamentos
    cur.execute('''
    CREATE TABLE IF NOT EXISTS agendamentos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente_id INTEGER,
        data_hora TEXT NOT NULL,
        descricao TEXT,
        status TEXT NOT NULL DEFAULT 'agendado',
        FOREIGN KEY(cliente_id) REFERENCES clientes(id)
    )
    ''')

    # Seed clientes
    cur.execute('SELECT COUNT(*) as total FROM clientes')
    if cur.fetchone()['total'] == 0:
        cur.executemany(
            'INSERT INTO clientes (nome, telefone, ultima_compra) VALUES (?, ?, ?)',
            [
                ('Maria Oliveira', '(41) 99999-1111', '2026-03-20'),
                ('João Pereira', '(41) 98888-2222', '2026-03-18'),
                ('Ana Souza', '(41) 97777-3333', '2026-03-10'),
            ],
        )

    # Seed produtos
    cur.execute('SELECT COUNT(*) as total FROM produtos')
    if cur.fetchone()['total'] == 0:
        cur.executemany(
            'INSERT INTO produtos (nome, quantidade, preco) VALUES (?, ?, ?)',
            [
                ('Armação Premium', 12, 299.90),
                ('Lente Antirreflexo', 25, 189.50),
                ('Óculos Infantil', 8, 149.00),
            ],
        )

    # Cria usuário admin padrão se não existir
    cur.execute('SELECT COUNT(*) as total FROM usuarios')
    if cur.fetchone()['total'] == 0:
        import bcrypt
        hashed = bcrypt.hashpw(b'admin123', bcrypt.gensalt()).decode()
        cur.execute(
            "INSERT INTO usuarios (username, hashed_password, role) VALUES (?, ?, 'admin')",
            ('admin', hashed),
        )

    # Garante que o admin existente tenha role = admin
    cur.execute("UPDATE usuarios SET role = 'admin' WHERE username = 'admin' AND role != 'admin'")

    conn.commit()
    conn.close()
