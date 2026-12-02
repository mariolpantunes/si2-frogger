"""Communication layer shared by every Frogger agent.

Students subclass `BaseFroggerAgent` and implement `deliberate`. The base class
connects to the server, introduces the agent (name and authors) and calls
`deliberate` on every state update of the real-time game.
"""

import argparse
import asyncio
import json
import logging
from typing import Any, ClassVar

import websockets

logging.basicConfig(level=logging.INFO, format="%(asctime)s - AGENT - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

DIRECTIONS = ("NORTH", "SOUTH", "EAST", "WEST")


class BaseFroggerAgent:
    """Abstract Frogger agent.

    Subclasses MUST implement `deliberate`; they SHOULD set `NAME` and
    `AUTHORS`, which the viewer shows.

    Attributes:
        player_id: Id assigned by the server (set after the handshake).
        width: Number of columns of the board.
        height: Number of rows of the board (row 0 is the start, the last row is the goal side).
    """

    NAME: ClassVar[str] = "Unnamed agent"
    AUTHORS: ClassVar[list[str]] = []

    def __init__(self, server_uri: str = "ws://localhost:8765/ws") -> None:
        """Creates the agent.

        Args:
            server_uri: WebSocket URI of the Frogger server.
        """
        self.server_uri = server_uri
        self.player_id: int | None = None
        self.width = 11
        self.height = 9

    async def run(self) -> None:
        """Connects to the server and plays until the connection closes."""
        try:
            async with websockets.connect(self.server_uri) as websocket:
                hello = {"client": "agent", "name": self.NAME, "authors": self.AUTHORS}
                await websocket.send(json.dumps(hello))
                async for message in websocket:
                    data = json.loads(message)
                    if data.get("type") == "setup":
                        self.player_id = data.get("player_id")
                        self.width = data.get("width", self.width)
                        self.height = data.get("height", self.height)
                        logger.info("Connected as player %s.", self.player_id)
                    elif data.get("type") == "update":
                        direction = await self._on_update(data)
                        if direction is not None:
                            await websocket.send(json.dumps({"action": "move", "direction": direction}))
        except (OSError, websockets.ConnectionClosed) as error:
            logger.error("Connection lost: %s", error)

    async def _on_update(self, data: dict[str, Any]) -> str | None:
        """Handles one state update; returns the direction to move, if any."""
        if data.get("game_over"):
            return None
        direction = await self.deliberate(data)
        if direction is not None and direction not in data.get("valid_actions", DIRECTIONS):
            logger.warning("Ignored a move outside valid_actions: %r", direction)
            return None
        return direction

    async def deliberate(self, state: dict[str, Any]) -> str | None:
        """Chooses the next move. MUST be implemented by subclasses.

        Called on every update (30 per second). The frog moves only when its
        cooldown has expired, so returning a direction every call is fine.

        Args:
            state: The world as seen by the agent, with the keys
                `frog_x` (float, column), `frog_y` (int, row), `lives`, `score`,
                `high_score`, `game_over`, `width`, `height`,
                `valid_actions` (subset of NORTH, SOUTH, EAST, WEST that stay on the board) and
                `obstacles`, a list of dicts with `x` (float, left edge), `y` (lane),
                `width`, `speed` (cells per second, sign gives the direction), `type`, `variant`.

        Returns:
            One of `"NORTH"`, `"SOUTH"`, `"EAST"`, `"WEST"`, or `None` to stay.
        """
        raise NotImplementedError("Subclasses must implement deliberate()")

    @classmethod
    def main(cls) -> None:
        """Command-line entry point: `python -m agents.my_agent [--uri URI]`."""
        parser = argparse.ArgumentParser(description=f"{cls.NAME} (Frogger agent).")
        parser.add_argument("--uri", default="ws://localhost:8765/ws", help="server WebSocket URI")
        args = parser.parse_args()
        try:
            asyncio.run(cls(args.uri).run())
        except KeyboardInterrupt:
            logger.info("Agent stopped.")
