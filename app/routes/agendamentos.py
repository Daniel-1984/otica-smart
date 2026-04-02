from fastapi import APIRouter, HTTPException
from app.database import get_connection
from app.schemas import AgendamentoCreate

router = APIRouter(prefix='/agendamentos', tags=['Agendamentos'])

QUERY_BASE = '''
    SELECT a.*, c.nome as cliente, c.telefone as telefone_cliente
    FROM agendamentos a
    LEFT JOIN clientes c ON c.id = a.cliente_id
'''


@router.get('')
def listar_agendamentos(data: str = None):
    conn = get_connection()
    if data:
        rows = conn.execute(
            QUERY_BASE + " WHERE date(a.data_hora) = ? ORDER BY a.data_hora ASC", (data,)
        ).fetchall()
    else:
        rows = conn.execute(QUERY_BASE + ' ORDER BY a.data_hora DESC').fetchall()
    conn.close()
    return [dict(row) for row in rows]


@router.post('')
def criar_agendamento(payload: AgendamentoCreate):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        'INSERT INTO agendamentos (cliente_id, data_hora, descricao, status) VALUES (?, ?, ?, ?)',
        (payload.cliente_id, payload.data_hora, payload.descricao, payload.status),
    )
    conn.commit()
    row = conn.execute(QUERY_BASE + ' WHERE a.id = ?', (cur.lastrowid,)).fetchone()
    conn.close()
    return dict(row)


@router.put('/{agend_id}')
def atualizar_agendamento(agend_id: int, payload: AgendamentoCreate):
    conn = get_connection()
    if not conn.execute('SELECT id FROM agendamentos WHERE id = ?', (agend_id,)).fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail='Agendamento não encontrado')
    conn.execute(
        'UPDATE agendamentos SET cliente_id=?, data_hora=?, descricao=?, status=? WHERE id=?',
        (payload.cliente_id, payload.data_hora, payload.descricao, payload.status, agend_id),
    )
    conn.commit()
    row = conn.execute(QUERY_BASE + ' WHERE a.id = ?', (agend_id,)).fetchone()
    conn.close()
    return dict(row)


@router.delete('/{agend_id}')
def deletar_agendamento(agend_id: int):
    conn = get_connection()
    conn.execute('DELETE FROM agendamentos WHERE id = ?', (agend_id,))
    conn.commit()
    conn.close()
    return {'ok': True}
