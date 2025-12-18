from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from app.agent import AnalyticsAgent
from app.shopify_client import ShopifyClient
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Shopify Analytics AI Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QuestionRequest(BaseModel):
    store_id: str
    question: str
    access_token: str

class QuestionResponse(BaseModel):
    answer: str
    confidence: str
    query_used: str = None

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/api/v1/analyze", response_model=QuestionResponse)
async def analyze_question(request: QuestionRequest):
    try:
        # Initialize Shopify client
        shopify_client = ShopifyClient(
            shop_domain=request.store_id,
            access_token=request.access_token
        )
        
        # Initialize AI agent
        agent = AnalyticsAgent(shopify_client=shopify_client)
        
        # Process the question
        result = await agent.process_question(request.question)
        
        return QuestionResponse(
            answer=result["answer"],
            confidence=result["confidence"],
            query_used=result.get("query_used")
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

