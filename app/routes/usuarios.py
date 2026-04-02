import bcrypt
from fastapi import APIRouter, HTTPException, Depends
from app.database import get_connection
from app.schemas import UsuarioCreate
from app.auth import get_usuario_atual

router = APIRouter(prefix='/usuarios', tags=['Usuarios'])


def require_admin(username: str = Depends(get_usuario_atual)):
    conn = get_connection()
    row = conn.execute('SELECT role FROM usuarios WHERE username = ?', (username,)).fetchone()
    conn.close()
    if not row or row['role'] != 'admin':
        raise HTTPException(status_code=403, detail='Acesso restrito ao administrador')
    return username


@router.get('')
def listar_usuarios(current: str = Depends(require_admin)):
    conn = get_connection()
    rows = conn.execute('SELECT id, username, role FROM usuarios ORDER BY id').fetchall()
    conn.close()
    return [dict(row) for row in rows]


@router.post('')
def criar_usuario(payload: UsuarioCreate, current: str = Depends(require_admin)):
    conn = get_connection()
    if conn.execute('SELECT id FROM usuarios WHERE username = ?', (payload.username,)).fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail='Usuário já existe')
    hashed = bcrypt.hashpw(payload.password.encode(), bcrypt.gensalt()).decode()
    cur = conn.cursor()
    cur.execute(
        'INSERT INTO usuarios (username, hashed_password, role) VALUES (?, ?, ?)',
        (payload.username, hashed, payload.role),
    )
    conn.commit()
    row = conn.execute('SELECT id, username, role FROM usuarios WHERE id = ?', (cur.lastrowid,)).fetchone()
    conn.close()
    return dict(row)


@router.put('/{user_id}')
def atualizar_usuario(user_id: int, payload: UsuarioCreate, current: str = Depends(require_admin)):
    conn = get_connection()
    if not conn.execute('SELECT id FROM usuarios WHERE id = ?', (user_id,)).fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail='Usuário não encontrado')
    hashed = bcrypt.hashpw(payload.password.encode(), bcrypt.gensalt()).decode()
    conn.execute(
        'UPDATE usuarios SET username=?, hashed_password=?, role=? WHERE id=?',
        (payload.username, hashed, payload.role, user_id),
    )
    conn.commit()
    row = conn.execute('SELECT id, username, role FROM usuarios WHERE id = ?', (user_id,)).fetchone()
    conn.close()
    return dict(row)


@router.delete('/{user_id}')
def deletar_usuario(user_id: int, current: str = Depends(require_admin)):
    conn = get_connection()
    row = conn.execute('SELECT username FROM usuarios WHERE id = ?', (user_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail='Usuário não encontrado')
    if row['username'] == current:
        conn.close()
        raise HTTPException(status_code=400, detail='Não é possível excluir seu próprio usuário')
    conn.execute('DELETE FROM usuarios WHERE id = ?', (user_id,))
    conn.commit()
    conn.close()
    return {'ok': True}
