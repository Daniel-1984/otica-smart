from fastapi import APIRouter
from app.database import get_connection

router = APIRouter(prefix='/dashboard', tags=['Dashboard'])


@router.get('')
def obter_dashboard():
    conn = get_connection()

    total_clientes = conn.execute('SELECT COUNT(*) AS total FROM clientes').fetchone()['total']
    total_produtos = conn.execute('SELECT COUNT(*) AS total FROM produtos').fetchone()['total']
    total_vendas = conn.execute('SELECT COUNT(*) AS total FROM vendas').fetchone()['total']
    faturamento = conn.execute('SELECT COALESCE(SUM(valor_total), 0) AS total FROM vendas').fetchone()['total']

    top_produto = conn.execute(
        '''
        SELECT p.nome, COALESCE(SUM(v.quantidade), 0) AS total
        FROM produtos p
        LEFT JOIN vendas v ON v.produto_id = p.id
        GROUP BY p.id, p.nome
        ORDER BY total DESC, p.nome ASC
        LIMIT 1
        '''
    ).fetchone()

    baixo_estoque = conn.execute(
        'SELECT COUNT(*) AS total FROM produtos WHERE quantidade <= 5'
    ).fetchone()['total']

    conn.close()

    return {
        'total_clientes': total_clientes,
        'total_produtos': total_produtos,
        'total_vendas': total_vendas,
        'faturamento': round(faturamento, 2),
        'produto_mais_vendido': dict(top_produto) if top_produto else None,
        'baixo_estoque': baixo_estoque,
    }
