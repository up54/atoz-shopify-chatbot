from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .settings import settings
from .routers import chat, ticket

app = FastAPI(title=f"{settings.COMPANY_NAME} Chatbot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router, prefix="/v1")
app.include_router(ticket.router, prefix="/v1")

@app.get("/")
def root():
    return {"service": "AtoZ Shopify Chatbot", "status": "ok"}