from fastapi import APIRouter
from app.database import get_connection

router = APIRouter(prefix='/relatorios', tags=['Relatorios'])


@router.get('/faturamento-mensal')
def faturamento_mensal():
    conn = get_connection()
    rows = conn.execute('''
        SELECT
            strftime('%Y-%m', data_venda) as mes,
            SUM(valor_total) as faturamento,
            COUNT(*) as total_vendas
        FROM vendas
        GROUP BY strftime('%Y-%m', data_venda)
        ORDER BY mes DESC
        LIMIT 12
    ''').fetchall()
    conn.close()
    return [dict(row) for row in reversed(rows)]


@router.get('/vendas-periodo')
def vendas_periodo(de: str, ate: str):
    conn = get_connection()
    rows = conn.execute('''
        SELECT v.*, c.nome as cliente, p.nome as produto
        FROM vendas v
        LEFT JOIN clientes c ON c.id = v.cliente_id
        LEFT JOIN produtos p ON p.id = v.produto_id
        WHERE date(v.data_venda) BETWEEN ? AND ?
        ORDER BY v.data_venda DESC
    ''', (de, ate)).fetchall()
    total = conn.execute(
        "SELECT COALESCE(SUM(valor_total), 0) as total FROM vendas WHERE date(data_venda) BETWEEN ? AND ?",
        (de, ate),
    ).fetchone()
    conn.close()
    return {'vendas': [dict(r) for r in rows], 'total': total['total']}


@router.get('/produtos-mais-vendidos')
def produtos_mais_vendidos():
    conn = get_connection()
    rows = conn.execute('''
        SELECT p.nome, SUM(v.quantidade) as total, SUM(v.valor_total) as faturamento
        FROM vendas v
        LEFT JOIN produtos p ON p.id = v.produto_id
        GROUP BY v.produto_id
        ORDER BY total DESC
        LIMIT 10
    ''').fetchall()
    conn.close()
    return [dict(row) for row in rows]


@router.get('/clientes-inativos')
def clientes_inativos(dias: int = 60):
    conn = get_connection()
    rows = conn.execute('''
        SELECT c.id, c.nome, c.telefone,
               MAX(v.data_venda) as ultima_compra,
               CAST(julianday('now') - julianday(MAX(v.data_venda)) AS INTEGER) as dias_sem_comprar
        FROM clientes c
        LEFT JOIN vendas v ON v.cliente_id = c.id
        GROUP BY c.id
        HAVING ultima_compra IS NULL OR dias_sem_comprar >= ?
        ORDER BY dias_sem_comprar DESC
    ''', (dias,)).fetchall()
    conn.close()
    return [dict(row) for row in rows]
