from fastapi import APIRouter, HTTPException
from app.database import get_connection
from app.schemas import OrdemCreate

router = APIRouter(prefix='/ordens', tags=['Ordens'])

QUERY_BASE = '''
    SELECT os.*, c.nome as cliente
    FROM ordens_servico os
    LEFT JOIN clientes c ON c.id = os.cliente_id
'''


@router.get('')
def listar_ordens(status: str = None):
    conn = get_connection()
    if status:
        rows = conn.execute(QUERY_BASE + ' WHERE os.status = ? ORDER BY os.id DESC', (status,)).fetchall()
    else:
        rows = conn.execute(QUERY_BASE + ' ORDER BY os.id DESC').fetchall()
    conn.close()
    return [dict(row) for row in rows]


@router.post('')
def criar_ordem(payload: OrdemCreate):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        'INSERT INTO ordens_servico (cliente_id, descricao, status, valor) VALUES (?, ?, ?, ?)',
        (payload.cliente_id, payload.descricao, payload.status, payload.valor),
    )
    conn.commit()
    row = conn.execute(QUERY_BASE + ' WHERE os.id = ?', (cur.lastrowid,)).fetchone()
    conn.close()
    return dict(row)


@router.put('/{ordem_id}')
def atualizar_ordem(ordem_id: int, payload: OrdemCreate):
    conn = get_connection()
    if not conn.execute('SELECT id FROM ordens_servico WHERE id = ?', (ordem_id,)).fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail='Ordem não encontrada')
    conn.execute(
        "UPDATE ordens_servico SET cliente_id=?, descricao=?, status=?, valor=?, data_atualizacao=datetime('now') WHERE id=?",
        (payload.cliente_id, payload.descricao, payload.status, payload.valor, ordem_id),
    )
    conn.commit()
    row = conn.execute(QUERY_BASE + ' WHERE os.id = ?', (ordem_id,)).fetchone()
    conn.close()
    return dict(row)


@router.delete('/{ordem_id}')
def deletar_ordem(ordem_id: int):
    conn = get_connection()
    if not conn.execute('SELECT id FROM ordens_servico WHERE id = ?', (ordem_id,)).fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail='Ordem não encontrada')
    conn.execute('DELETE FROM ordens_servico WHERE id = ?', (ordem_id,))
    conn.commit()
    conn.close()
    return {'ok': True}
