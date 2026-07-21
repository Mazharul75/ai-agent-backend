from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uuid
import httpx

app = FastAPI()

# This allows the frontend to talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# This defines what data we expect from the frontend
class ArticleRequest(BaseModel):
    email: str
    article_url: str

# PASTE YOUR N8N PRODUCTION URL HERE:
N8N_WEBHOOK_URL = "http://localhost:5678/webhook/process-article"

@app.post("/api/process")
async def process_article(request: ArticleRequest):
    # Generate a unique ID for this request
    session_id = str(uuid.uuid4())
    
    # Package the data
    payload = {
        "email": request.email,
        "article_url": request.article_url,
        "session_id": session_id
    }
    
    # Send the data to n8n
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(N8N_WEBHOOK_URL, json=payload)
            response.raise_for_status() 
        except httpx.HTTPError as e:
            raise HTTPException(status_code=500, detail=f"n8n failed: {str(e)}")
            
    # Send a success message back to the frontend
    return {"message": "Success! Check your email.", "session_id": session_id}