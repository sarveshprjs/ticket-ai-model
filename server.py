"""
FastAPI Server for Ticket AI Model
Run: uvicorn server:app --reload
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from ticket_ai import process_ticket, process_batch, group_by_category, to_dict

app = FastAPI(
    title="Ticket AI API",
    description="Auto-classify and answer support tickets",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class SingleTicketRequest(BaseModel):
    id: Optional[int] = 1
    text: str


class BatchTicketRequest(BaseModel):
    tickets: List[SingleTicketRequest]


@app.get("/")
def root():
    return {"message": "Ticket AI Model is running", "version": "1.0.0"}


@app.post("/classify")
def classify_single(req: SingleTicketRequest):
    ticket = process_ticket(req.id, req.text)
    return to_dict(ticket)


@app.post("/classify/batch")
def classify_batch(req: BatchTicketRequest):
    raw = [{"id": t.id, "text": t.text} for t in req.tickets]
    results = process_batch(raw)
    groups = group_by_category(results)
    return {
        "total": len(results),
        "groups": {k: [to_dict(t) for t in v] for k, v in groups.items()},
    }


@app.get("/categories")
def get_categories():
    return {
        "categories": [
            {"name": "Authentication", "description": "Password resets, 2FA, account security"},
            {"name": "Account Access", "description": "Login failures, lockouts, access issues"},
            {"name": "HR / Leave", "description": "Leave balance, attendance, HR queries"},
            {"name": "Unclassified", "description": "Tickets requiring manual review"},
        ]
    }
