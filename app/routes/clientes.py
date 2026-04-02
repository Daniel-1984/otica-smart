from fastapi import APIRouter, HTTPException
from app.database import get_connection
from app.schemas import ClienteCreate

router = APIRouter(prefix='/clientes', tags=['Clientes'])


@router.get('')
def listar_clientes():
    conn = get_connection()
    rows = conn.execute('SELECT * FROM clientes ORDER BY id DESC').fetchall()
    conn.close()
    return [dict(row) for row in rows]


@router.post('')
def criar_cliente(payload: ClienteCreate):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        'INSERT INTO clientes (nome, telefone, ultima_compra) VALUES (?, ?, ?)',
        (payload.nome, payload.telefone, payload.ultima_compra),
    )
    conn.commit()
    new_id = cur.lastrowid
    row = conn.execute('SELECT * FROM clientes WHERE id = ?', (new_id,)).fetchone()
    conn.close()
    return dict(row)


@router.get('/{cliente_id}')
def obter_cliente(cliente_id: int):
    conn = get_connection()
    row = conn.execute('SELECT * FROM clientes WHERE id = ?', (cliente_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail='Cliente não encontrado')
    return dict(row)


@router.put('/{cliente_id}')
def atualizar_cliente(cliente_id: int, payload: ClienteCreate):
    conn = get_connection()
    row = conn.execute('SELECT id FROM clientes WHERE id = ?', (cliente_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail='Cliente não encontrado')
    conn.execute(
        'UPDATE clientes SET nome=?, telefone=?, ultima_compra=? WHERE id=?',
        (payload.nome, payload.telefone, payload.ultima_compra, cliente_id),
    )
    conn.commit()
    row = conn.execute('SELECT * FROM clientes WHERE id = ?', (cliente_id,)).fetchone()
    conn.close()
    return dict(row)


@router.delete('/{cliente_id}')
def deletar_cliente(cliente_id: int):
    conn = get_connection()
    row = conn.execute('SELECT id FROM clientes WHERE id = ?', (cliente_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail='Cliente não encontrado')
    conn.execute('DELETE FROM clientes WHERE id = ?', (cliente_id,))
    conn.commit()
    conn.close()
    return {'ok': True}
