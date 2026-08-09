import asyncio
from collections import defaultdict
from fastapi import WebSocket


class ConnectionManager:
    """Broadcasts typed events to independently reconnecting dashboard clients."""

    def __init__(self) -> None:
        self._connections: dict[str, set[WebSocket]] = defaultdict(set)

    async def connect(self, channel: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections[channel].add(websocket)

    def disconnect(self, channel: str, websocket: WebSocket) -> None:
        self._connections[channel].discard(websocket)

    async def broadcast(self, channel: str, event: dict) -> None:
        failed: list[WebSocket] = []
        for websocket in list(self._connections[channel]):
            try:
                await websocket.send_json(event)
            except RuntimeError:
                failed.append(websocket)
        for websocket in failed:
            self.disconnect(channel, websocket)


manager = ConnectionManager()

