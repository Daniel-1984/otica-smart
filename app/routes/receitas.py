from fastapi import APIRouter, HTTPException
from app.database import get_connection
from app.schemas import ReceitaCreate

router = APIRouter(prefix='/receitas', tags=['Receitas'])

QUERY_BASE = '''
    SELECT r.*, c.nome as cliente
    FROM receitas r
    LEFT JOIN clientes c ON c.id = r.cliente_id
'''


@router.get('')
def listar_receitas():
    conn = get_connection()
    rows = conn.execute(QUERY_BASE + ' ORDER BY r.id DESC').fetchall()
    conn.close()
    return [dict(row) for row in rows]


@router.get('/cliente/{cliente_id}')
def receitas_do_cliente(cliente_id: int):
    conn = get_connection()
    rows = conn.execute(QUERY_BASE + ' WHERE r.cliente_id = ? ORDER BY r.data DESC', (cliente_id,)).fetchall()
    conn.close()
    return [dict(row) for row in rows]


@router.post('')
def criar_receita(payload: ReceitaCreate):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        '''INSERT INTO receitas
        (cliente_id, od_esf, od_cil, od_eixo, oe_esf, oe_cil, oe_eixo, adicao, dnp, observacao, data)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
        (payload.cliente_id, payload.od_esf, payload.od_cil, payload.od_eixo,
         payload.oe_esf, payload.oe_cil, payload.oe_eixo, payload.adicao,
         payload.dnp, payload.observacao, payload.data),
    )
    conn.commit()
    row = conn.execute(QUERY_BASE + ' WHERE r.id = ?', (cur.lastrowid,)).fetchone()
    conn.close()
    return dict(row)


@router.delete('/{receita_id}')
def deletar_receita(receita_id: int):
    conn = get_connection()
    if not conn.execute('SELECT id FROM receitas WHERE id = ?', (receita_id,)).fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail='Receita não encontrada')
    conn.execute('DELETE FROM receitas WHERE id = ?', (receita_id,))
    conn.commit()
    conn.close()
    return {'ok': True}
