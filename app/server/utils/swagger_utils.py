import secrets

from fastapi import HTTPException, status
from fastapi.param_functions import Depends
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from app.server.config import env
from app.server.static import localization

security_basic = HTTPBasic()


def authorize_docs(credentials: HTTPBasicCredentials = Depends(security_basic)):
    correct_username = secrets.compare_digest(credentials.username, env.DOC_USERNAME)
    correct_password = secrets.compare_digest(credentials.password, env.DOC_PASSWORD)

    if not (correct_username and correct_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=localization.EXCEPTION_USERNAME_PASSWORD_INVALID, headers={'WWW-Authenticate': 'Basic'})
    return credentials.username
