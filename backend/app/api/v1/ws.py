from fastapi import APIRouter, Depends, WebSocket
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.services.realtime import websocket_endpoint

router = APIRouter()


@router.websocket("/ws")
async def ws(websocket: WebSocket, db: Session = Depends(get_db)):
    await websocket_endpoint(websocket, db)
