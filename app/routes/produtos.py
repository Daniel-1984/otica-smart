from fastapi import APIRouter, HTTPException
from app.database import get_connection
from app.schemas import ProdutoCreate

router = APIRouter(prefix='/produtos', tags=['Produtos'])


@router.get('')
def listar_produtos():
    conn = get_connection()
    rows = conn.execute('SELECT * FROM produtos ORDER BY id DESC').fetchall()
    conn.close()
    return [dict(row) for row in rows]


@router.post('')
def criar_produto(payload: ProdutoCreate):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        'INSERT INTO produtos (nome, quantidade, preco) VALUES (?, ?, ?)',
        (payload.nome, payload.quantidade, payload.preco),
    )
    conn.commit()
    new_id = cur.lastrowid
    row = conn.execute('SELECT * FROM produtos WHERE id = ?', (new_id,)).fetchone()
    conn.close()
    return dict(row)


@router.get('/baixo-estoque')
def baixo_estoque():
    conn = get_connection()
    rows = conn.execute(
        'SELECT * FROM produtos WHERE quantidade <= 5 ORDER BY quantidade ASC, nome ASC'
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


@router.get('/{produto_id}')
def obter_produto(produto_id: int):
    conn = get_connection()
    row = conn.execute('SELECT * FROM produtos WHERE id = ?', (produto_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail='Produto não encontrado')
    return dict(row)


@router.put('/{produto_id}')
def atualizar_produto(produto_id: int, payload: ProdutoCreate):
    conn = get_connection()
    row = conn.execute('SELECT id FROM produtos WHERE id = ?', (produto_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail='Produto não encontrado')
    conn.execute(
        'UPDATE produtos SET nome=?, quantidade=?, preco=? WHERE id=?',
        (payload.nome, payload.quantidade, payload.preco, produto_id),
    )
    conn.commit()
    row = conn.execute('SELECT * FROM produtos WHERE id = ?', (produto_id,)).fetchone()
    conn.close()
    return dict(row)


@router.delete('/{produto_id}')
def deletar_produto(produto_id: int):
    conn = get_connection()
    row = conn.execute('SELECT id FROM produtos WHERE id = ?', (produto_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail='Produto não encontrado')
    conn.execute('DELETE FROM produtos WHERE id = ?', (produto_id,))
    conn.commit()
    conn.close()
    return {'ok': True}
