from collections.abc import AsyncGenerator
from dataclasses import dataclass, field
from typing import Any

from anyio import create_memory_object_stream


@dataclass
class EventBus:
    send_stream: Any
    receive_stream: Any

    async def publish(self, event: dict[str, Any]) -> None:
        await self.send_stream.send(event)

    async def subscribe(self) -> AsyncGenerator[dict[str, Any], None]:
        async with self.receive_stream:
            async for item in self.receive_stream:
                yield item


@dataclass
class EventHub:
    _buses: dict[str, EventBus] = field(default_factory=dict)

    def for_session(self, session_id: str) -> EventBus:
        if session_id not in self._buses:
            send, receive = create_memory_object_stream[dict[str, Any]](256)
            self._buses[session_id] = EventBus(send_stream=send, receive_stream=receive)
        return self._buses[session_id]


event_hub = EventHub()
