from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from typing import List
from fastapi.encoders import jsonable_encoder

from app import crud, models, schemas, agent
from app.database import SessionLocal, engine
from app.websockets import manager

models.Base.metadata.create_all(bind=engine)

app = FastAPI()


@app.get("/")
def read_root():
    return {"message": "Hello World"}


# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/chats/", response_model=schemas.ChatSession)
def create_chat_session(chat: schemas.ChatSessionCreate, db: Session = Depends(get_db)):
    return crud.create_chat_session(db=db, chat_session=chat)


@app.get("/chats/", response_model=List[schemas.ChatSession])
def read_chat_sessions(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    chats = crud.get_chat_sessions(db, skip=skip, limit=limit)
    return chats


@app.get("/chats/{chat_id}", response_model=schemas.ChatSession)
def read_chat_session(chat_id: int, db: Session = Depends(get_db)):
    db_chat = crud.get_chat_session(db, chat_session_id=chat_id)
    if db_chat is None:
        raise HTTPException(status_code=404, detail="Chat not found")
    return db_chat


@app.delete("/chats/{chat_id}", response_model=schemas.ChatSession)
def delete_chat_session(chat_id: int, db: Session = Depends(get_db)):
    db_chat = crud.delete_chat_session(db, chat_session_id=chat_id)
    if db_chat is None:
        raise HTTPException(status_code=404, detail="Chat not found")
    return db_chat


@app.get("/chats/{chat_id}/messages/", response_model=List[schemas.Message])
def read_messages(
    chat_id: int, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
):
    messages = crud.get_messages(db, chat_session_id=chat_id, skip=skip, limit=limit)
    return messages


@app.post("/chats/{chat_id}/messages/", response_model=schemas.Message)
async def create_message_for_chat(
    chat_id: int, message: schemas.MessageCreate, db: Session = Depends(get_db)
):
    db_chat = crud.get_chat_session(db, chat_session_id=chat_id)
    if db_chat is None:
        raise HTTPException(status_code=404, detail="Chat not found")

    # Save user message
    user_message = crud.create_message(db=db, message=message, chat_session_id=chat_id)
    await manager.broadcast(jsonable_encoder(user_message), chat_id)

    # Get chat history
    chat_history = crud.get_messages(db, chat_session_id=chat_id)

    # Generate response
    ai_response = await agent.get_ai_response(chat_history, message.content)

    # Save AI response
    ai_message_schema = schemas.MessageCreate(role="assistant", content=ai_response.content)
    ai_message = crud.create_message(db=db, message=ai_message_schema, chat_session_id=chat_id)
    await manager.broadcast(jsonable_encoder(ai_message), chat_id)
    
    return ai_message

@app.websocket("/ws/{chat_id}")
async def websocket_endpoint(websocket: WebSocket, chat_id: int):
    await manager.connect(websocket, chat_id)
    try:
        while True:
            data = await websocket.receive_text()
            # In a real app, you would handle incoming messages here
            # For example, you could pass them to the create_message_for_chat function
            await manager.send_personal_message(f"Echo: {data}", websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket, chat_id)


