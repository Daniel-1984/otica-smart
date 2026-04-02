from fastapi import APIRouter, HTTPException
from app.database import get_connection
from app.schemas import FornecedorCreate

router = APIRouter(prefix='/fornecedores', tags=['Fornecedores'])


@router.get('')
def listar_fornecedores():
    conn = get_connection()
    rows = conn.execute('SELECT * FROM fornecedores ORDER BY id DESC').fetchall()
    conn.close()
    return [dict(row) for row in rows]


@router.post('')
def criar_fornecedor(payload: FornecedorCreate):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        'INSERT INTO fornecedores (nome, telefone, email, cnpj) VALUES (?, ?, ?, ?)',
        (payload.nome, payload.telefone, payload.email, payload.cnpj),
    )
    conn.commit()
    row = conn.execute('SELECT * FROM fornecedores WHERE id = ?', (cur.lastrowid,)).fetchone()
    conn.close()
    return dict(row)


@router.put('/{forn_id}')
def atualizar_fornecedor(forn_id: int, payload: FornecedorCreate):
    conn = get_connection()
    if not conn.execute('SELECT id FROM fornecedores WHERE id = ?', (forn_id,)).fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail='Fornecedor não encontrado')
    conn.execute(
        'UPDATE fornecedores SET nome=?, telefone=?, email=?, cnpj=? WHERE id=?',
        (payload.nome, payload.telefone, payload.email, payload.cnpj, forn_id),
    )
    conn.commit()
    row = conn.execute('SELECT * FROM fornecedores WHERE id = ?', (forn_id,)).fetchone()
    conn.close()
    return dict(row)


@router.delete('/{forn_id}')
def deletar_fornecedor(forn_id: int):
    conn = get_connection()
    conn.execute('DELETE FROM fornecedores WHERE id = ?', (forn_id,))
    conn.commit()
    conn.close()
    return {'ok': True}
