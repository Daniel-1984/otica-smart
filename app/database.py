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

    cur.execute('''
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        hashed_password TEXT NOT NULL
    )
    ''')

    # Cria usuário admin padrão se não existir
    cur.execute('SELECT COUNT(*) as total FROM usuarios')
    if cur.fetchone()['total'] == 0:
        import bcrypt
        hashed = bcrypt.hashpw(b'admin123', bcrypt.gensalt()).decode()
        cur.execute(
            'INSERT INTO usuarios (username, hashed_password) VALUES (?, ?)',
            ('admin', hashed),
        )

    conn.commit()
    conn.close()
