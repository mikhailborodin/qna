from sqlalchemy.orm import Session

from . import models, schemas


def get_chat_session(db: Session, chat_session_id: int):
    return db.query(models.ChatSession).filter(models.ChatSession.id == chat_session_id).first()


def get_chat_sessions(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.ChatSession).offset(skip).limit(limit).all()


def create_chat_session(db: Session, chat_session: schemas.ChatSessionCreate):
    db_chat_session = models.ChatSession()
    db.add(db_chat_session)
    db.commit()
    db.refresh(db_chat_session)
    return db_chat_session


def delete_chat_session(db: Session, chat_session_id: int):
    db_chat_session = db.query(models.ChatSession).filter(models.ChatSession.id == chat_session_id).first()
    if db_chat_session:
        db.delete(db_chat_session)
        db.commit()
    return db_chat_session


def get_messages(db: Session, chat_session_id: int, skip: int = 0, limit: int = 100):
    return db.query(models.Message).filter(models.Message.chat_session_id == chat_session_id).order_by(models.Message.created_at.asc()).offset(skip).limit(limit).all()


def create_message(db: Session, message: schemas.MessageCreate, chat_session_id: int):
    db_message = models.Message(**message.model_dump(), chat_session_id=chat_session_id)
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    return db_message
