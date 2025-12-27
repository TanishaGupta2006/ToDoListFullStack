from fastapi import FastAPI
from auth import router as auth_router
from todos import router as todos_router
from todos import router as todos_router
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(todos_router)

app.include_router(auth_router)
app.include_router(todos_router)

@app.get("/")
def root():
    return {"message": "Backend is running"}
