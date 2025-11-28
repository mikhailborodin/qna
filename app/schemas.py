from pydantic import BaseModel, Field
import datetime
from typing import List, Optional


class MessageBase(BaseModel):
    role: str
    content: str


class MessageCreate(MessageBase):
    pass


class Message(MessageBase):
    id: int
    chat_session_id: int
    created_at: datetime.datetime

    model_config = {"from_attributes": True}


class ChatSessionBase(BaseModel):
    pass


class ChatSessionCreate(ChatSessionBase):
    pass


class ChatSession(ChatSessionBase):
    id: int
    created_at: datetime.datetime
    messages: List[Message] = Field(default_factory=list)

    model_config = {"from_attributes": True}
