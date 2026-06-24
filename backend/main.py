from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .database import engine
from . import models
from .routers import analytics, agent, auth, complaints, speech

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title='Sentiport Customer Feedback')

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_methods=['*'],
    allow_headers=['*'],
)

BASE_DIR = Path(__file__).resolve().parent.parent
app.mount('/static', StaticFiles(directory=BASE_DIR / 'frontend' / 'static'), name='static')


@app.get('/', include_in_schema=False)
def root():
    return FileResponse(BASE_DIR / 'frontend' / 'index.html')


@app.get('/dashboard', include_in_schema=False)
def dashboard():
    return FileResponse(BASE_DIR / 'frontend' / 'dashboard.html')


app.include_router(auth.router, prefix='/auth', tags=['auth'])
app.include_router(complaints.router, prefix='/feedback', tags=['feedback'])
app.include_router(analytics.router, prefix='/analytics', tags=['analytics'])
app.include_router(agent.router, prefix='/agent', tags=['agent'])
app.include_router(speech.router, prefix='/speech', tags=['speech'])
