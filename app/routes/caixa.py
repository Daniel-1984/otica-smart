from fastapi import APIRouter
from app.database import get_connection
from app.schemas import CaixaCreate

router = APIRouter(prefix='/caixa', tags=['Caixa'])


@router.get('')
def listar_movimentos(data: str = None):
    conn = get_connection()
    if data:
        rows = conn.execute(
            "SELECT * FROM caixa WHERE date(data) = ? ORDER BY id DESC", (data,)
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM caixa ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(row) for row in rows]


@router.get('/saldo')
def saldo():
    conn = get_connection()
    row = conn.execute('''
        SELECT
            COALESCE(SUM(CASE WHEN tipo='entrada' THEN valor ELSE 0 END), 0) as total_entradas,
            COALESCE(SUM(CASE WHEN tipo='saida' THEN valor ELSE 0 END), 0) as total_saidas,
            COALESCE(SUM(CASE WHEN tipo='entrada' THEN valor ELSE -valor END), 0) as saldo
        FROM caixa
    ''').fetchone()
    conn.close()
    return dict(row)


@router.post('')
def criar_movimento(payload: CaixaCreate):
    conn = get_connection()
    cur = conn.cursor()
    data = payload.data or None
    cur.execute(
        "INSERT INTO caixa (tipo, descricao, valor, categoria, data) VALUES (?, ?, ?, ?, COALESCE(?, datetime('now')))",
        (payload.tipo, payload.descricao, payload.valor, payload.categoria, data),
    )
    conn.commit()
    row = conn.execute('SELECT * FROM caixa WHERE id = ?', (cur.lastrowid,)).fetchone()
    conn.close()
    return dict(row)


@router.delete('/{mov_id}')
def deletar_movimento(mov_id: int):
    conn = get_connection()
    conn.execute('DELETE FROM caixa WHERE id = ?', (mov_id,))
    conn.commit()
    conn.close()
    return {'ok': True}
