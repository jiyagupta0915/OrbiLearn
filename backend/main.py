from fastapi import FastAPI
from routes.process import router as process_router
from fastapi.middleware.cors import CORSMiddleware
from routes import quiz
from routes.quiztracker import router as quiztracker_router

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(process_router, prefix="/api")
app.include_router(quiz.router, prefix="/api")
app.include_router(quiztracker_router, prefix="/api")