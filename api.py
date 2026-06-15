import os
import asyncio
import json
from fastapi import FastAPI, WebSocket, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from world import MultiAgentSystem
import messages
from whatsapp.whatsapp_sender import WhatsAppSender
from telegram.telegram_sender import TelegramSender

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global system instance
system = MultiAgentSystem()
system.running = True

class CreateAgentsRequest(BaseModel):
    topic: str

class ChatRequest(BaseModel):
    agent_name: str
    message: str

class PlaygroundRequest(BaseModel):
    query: str

class WhatsAppRequest(BaseModel):
    message: str
    phone_number: str

class TelegramRequest(BaseModel):
    message: str

@app.on_event("startup")
async def startup_event():
    await system.initialize()

@app.on_event("shutdown")
async def shutdown_event():
    await system.stop()

@app.get("/status")
async def get_status():
    return {"active_agents": list(system.active_agents.keys())}

@app.post("/create_agents")
async def create_agents(request: CreateAgentsRequest):
    try:
        # Create agents
        await system.create_agents(4, request.topic)
        
        # Read the generated ideas/personalities
        agents_data = []
        for i in range(1, 5):
            agent_name = f"agent{i}"
            try:
                with open(f"idea_{agent_name}.md", "r", encoding="utf-8", errors="replace") as f:
                    idea_content = f.read()
                
                # Extract some metadata if possible, or just send the raw markdown
                agents_data.append({
                    "name": agent_name,
                    "description": idea_content
                })
            except FileNotFoundError:
                continue
                
        return {"status": "success", "agents": agents_data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
async def chat(request: ChatRequest):
    response = await system.chat_with_agent(request.agent_name, request.message)
    return {"response": response}

@app.post("/playground")
async def playground(request: PlaygroundRequest):
    # Depending on how playground_mode is implemented, we might want to capture individual responses
    # world.py playground_mode returns the final synthesis string.
    # To "show agents talking", we might want to customize playground_mode in a subclass or modify world.py
    # For now, let's use the default and return the result.
    response = await system.playground_mode(request.query, return_transcript=True)
    if isinstance(response, dict):
        return response
    return {"synthesis": response, "responses": []}


@app.post("/send_whatsapp")
async def send_whatsapp(req: WhatsAppRequest):
    if not req.message or not req.phone_number:
        raise HTTPException(status_code=400, detail="message and phone_number are required")
    success = WhatsAppSender.send_message(req.message, req.phone_number)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to send WhatsApp message")
    return {"status": "sent"}


@app.post("/send_telegram")
async def send_telegram(req: TelegramRequest):
    if not req.message:
        raise HTTPException(status_code=400, detail="message is required")
    success = TelegramSender.send_message(req.message)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to send Telegram message")
    return {"status": "sent"}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            # Keep alive or listen for client messages
            data = await websocket.receive_text()
            # We could potentially echo logs here if we implement a log queue
    except Exception:
        pass
