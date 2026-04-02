from fastapi import APIRouter, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import Depends
from app.database import get_connection
from app.auth import verificar_senha, criar_token

router = APIRouter(prefix='/auth', tags=['Auth'])


@router.post('/login')
def login(form: OAuth2PasswordRequestForm = Depends()):
    conn = get_connection()
    row = conn.execute(
        'SELECT * FROM usuarios WHERE username = ?', (form.username,)
    ).fetchone()
    conn.close()

    if not row or not verificar_senha(form.password, row['hashed_password']):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Usuário ou senha incorretos',
        )

    token = criar_token({'sub': row['username'], 'role': row['role']})
    return {'access_token': token, 'token_type': 'bearer', 'role': row['role']}
