from contextlib import asynccontextmanager

from fastapi import APIRouter, Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.openapi.docs import get_redoc_html, get_swagger_ui_html, get_swagger_ui_oauth2_redirect_html
from fastapi.openapi.utils import get_openapi
from fastapi.responses import ORJSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.server.config import env
from app.server.handler.error_handler import http_exception_handler, validation_exception_handler
from app.server.logger.custom_logger import logger
from app.server.middlewares.exceptions import ExceptionHandlerMiddleware
from app.server.middlewares.request_gzip import GzipRoute
from app.server.middlewares.tracker import RequestsTrackerMiddleware
from app.server.routes.agents import router as AGENTS_ROUTER
from app.server.static import enums
from app.server.utils import date_utils
from app.server.utils.swagger_utils import authorize_docs


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Startup
    logger.debug(f'App startup: {str(date_utils.get_current_date_time())}')
    # await mongo_utils.create_indexes()

    yield

    # Shutdown
    logger.debug(f'App shutdown: {str(date_utils.get_current_date_time())}')


app = FastAPI(
    docs_url=None,
    redoc_url=None,
    root_path=env.PROXY_API_PREFIX,
    title=env.APP_TITLE,
    version=env.APP_VERSION,
    swagger_ui_parameters={'defaultModelsExpandDepth': -1},
    default_response_class=ORJSONResponse,
    lifespan=lifespan,
    debug=(env.ENVIRONMENT == enums.Environment.LOCAL.value),
)

GZIP_REQUEST_ROUTE = APIRouter(route_class=GzipRoute)

# add routes
app.include_router(GZIP_REQUEST_ROUTE)
app.include_router(AGENTS_ROUTER, prefix='/api/v1', tags=['Agents APIs'])

# add exception handlers
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)

# add middlewares
app.add_middleware(ExceptionHandlerMiddleware)
app.add_middleware(RequestsTrackerMiddleware)
app.add_middleware(GZipMiddleware, minimum_size=1000)

if hasattr(env, 'ALLOWED_ORIGINS') and env.ALLOWED_ORIGINS:
    allowed_origins = [origin.strip() for origin in env.ALLOWED_ORIGINS.split(',') if origin.strip()]
else:
    allowed_origins = ['*']

app.add_middleware(CORSMiddleware, allow_origins=allowed_origins, allow_credentials=True, allow_methods=['*'], allow_headers=['*'])


@app.get('/', include_in_schema=False)
async def home():
    return {'message': f'Welcome to {env.APP_TITLE}', 'version': env.APP_VERSION}


@app.get('/docs', include_in_schema=False)
async def get_documentation(request: Request, _username: str = Depends(authorize_docs)):
    return get_swagger_ui_html(
        openapi_url=f"{request.scope.get('root_path') or ''}{app.openapi_url}", oauth2_redirect_url=app.swagger_ui_oauth2_redirect_url, title=app.title, swagger_ui_parameters=app.swagger_ui_parameters
    )


@app.get('/redoc', include_in_schema=False)
async def get_redoc_documentation(request: Request, _username: str = Depends(authorize_docs)):
    return get_redoc_html(openapi_url=f"{request.scope.get('root_path') or ''}{app.openapi_url}", title=app.title)


@app.get(app.swagger_ui_oauth2_redirect_url, include_in_schema=False)
async def swagger_ui_redirect():
    return get_swagger_ui_oauth2_redirect_html()


@app.get('/openapi.json', include_in_schema=False)
async def openapi(_username: str = Depends(authorize_docs)):
    return get_openapi(title=app.title, version=app.version, routes=app.routes)
