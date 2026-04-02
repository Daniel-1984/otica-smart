from fastapi import APIRouter, HTTPException
from app.database import get_connection
from app.schemas import VendaCreate



router = APIRouter(prefix='/vendas', tags=['Vendas'])


@router.get('')
def listar_vendas():
    conn = get_connection()
    rows = conn.execute(
        '''
        SELECT
            v.id,
            c.nome AS cliente,
            p.nome AS produto,
            v.quantidade,
            v.valor_total,
            v.data_venda
        FROM vendas v
        JOIN clientes c ON c.id = v.cliente_id
        JOIN produtos p ON p.id = v.produto_id
        ORDER BY v.id DESC
        '''
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


@router.post('')
def criar_venda(payload: VendaCreate):
    conn = get_connection()
    cur = conn.cursor()

    cliente = conn.execute('SELECT * FROM clientes WHERE id = ?', (payload.cliente_id,)).fetchone()
    if not cliente:
        conn.close()
        raise HTTPException(status_code=404, detail='Cliente não encontrado')

    produto = conn.execute('SELECT * FROM produtos WHERE id = ?', (payload.produto_id,)).fetchone()
    if not produto:
        conn.close()
        raise HTTPException(status_code=404, detail='Produto não encontrado')

    if produto['quantidade'] < payload.quantidade:
        conn.close()
        raise HTTPException(status_code=400, detail='Estoque insuficiente')

    valor_total = round(produto['preco'] * payload.quantidade, 2)

    cur.execute(
        'INSERT INTO vendas (cliente_id, produto_id, quantidade, valor_total) VALUES (?, ?, ?, ?)',
        (payload.cliente_id, payload.produto_id, payload.quantidade, valor_total),
    )

    cur.execute(
        'UPDATE produtos SET quantidade = quantidade - ? WHERE id = ?',
        (payload.quantidade, payload.produto_id),
    )

    cur.execute(
        "UPDATE clientes SET ultima_compra = datetime('now', 'localtime') WHERE id = ?",
        (payload.cliente_id,),
    )

    conn.commit()
    venda_id = cur.lastrowid
    row = conn.execute(
        '''
        SELECT
            v.id,
            c.nome AS cliente,
            p.nome AS produto,
            v.quantidade,
            v.valor_total,
            v.data_venda
        FROM vendas v
        JOIN clientes c ON c.id = v.cliente_id
        JOIN produtos p ON p.id = v.produto_id
        WHERE v.id = ?
        ''',
        (venda_id,),
    ).fetchone()
    conn.close()
    return dict(row)


@router.delete('/{venda_id}')
def deletar_venda(venda_id: int):
    conn = get_connection()
    venda = conn.execute('SELECT * FROM vendas WHERE id = ?', (venda_id,)).fetchone()
    if not venda:
        conn.close()
        raise HTTPException(status_code=404, detail='Venda não encontrada')
    # Devolve estoque ao produto
    conn.execute(
        'UPDATE produtos SET quantidade = quantidade + ? WHERE id = ?',
        (venda['quantidade'], venda['produto_id']),
    )
    conn.execute('DELETE FROM vendas WHERE id = ?', (venda_id,))
    conn.commit()
    conn.close()
    return {'ok': True}
