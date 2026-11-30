"""Native FastAPI WebSocket fan-out. No extra broker is introduced."""
from __future__ import annotations

import asyncio
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any

from fastapi import WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session

from app.core.config import STAFF_ROLES
from app.core.security import decode_token
from app.models.user import User


class ConnectionManager:
    def __init__(self) -> None:
        self._channels: dict[str, set[WebSocket]] = defaultdict(set)
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket, channels: list[str]) -> None:
        await websocket.accept()
        async with self._lock:
            for channel in channels:
                self._channels[channel].add(websocket)

    async def disconnect(self, websocket: WebSocket, channels: list[str]) -> None:
        async with self._lock:
            for channel in channels:
                self._channels[channel].discard(websocket)
                if not self._channels[channel]:
                    self._channels.pop(channel, None)

    async def publish(self, event: dict[str, Any], channels: list[str]) -> None:
        payload = dict(event)
        payload.setdefault("timestamp", datetime.now(timezone.utc).isoformat())
        async with self._lock:
            targets = [self._channels.get(channel, set()).copy() for channel in channels]
        for group in targets:
            for websocket in group:
                try:
                    await websocket.send_json(payload)
                except Exception:
                    async with self._lock:
                        for channel in channels:
                            self._channels.get(channel, set()).discard(websocket)

    def subscriber_count(self, channel: str) -> int:
        return len(self._channels.get(channel, set()))


manager = ConnectionManager()

STAFF_ROLES = {"admin", "admissions_officer", "counselor"}


async def websocket_endpoint(websocket: WebSocket, db: Session) -> None:
    token = websocket.query_params.get("token")
    user = None
    if token:
        payload = decode_token(token)
        if payload:
            user = db.query(User).filter(User.username == payload.get("sub")).first()
            if user:
                user = {"id": user.id, "username": user.username, "role": user.role}

    if user is None:
        await websocket.close(code=4401, reason="Authentication required")
        return

    channels = [f"user:{user['id']}", f"role:{user['role']}"]
    if user["role"] in STAFF_ROLES:
        channels.append("role:admin")

    await manager.connect(websocket, channels)
    try:
        await websocket.send_json({"type": "connected", "channels": channels})
        while True:
            # Inbound frames are only used as keep-alives; all state changes go
            # through authenticated HTTP endpoints.
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        await manager.disconnect(websocket, channels)
