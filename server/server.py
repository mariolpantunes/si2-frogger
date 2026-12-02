__author__ = "Mário Antunes"
__version__ = "1.2.0"
__email__ = "mario.antunes@ua.pt"
__status__ = "Development"

import argparse
import logging
from pathlib import Path
from typing import Any

import aigf.interface as interface
import aigf.main as aigf_main

from . import logic

logging.basicConfig(level=logging.INFO, format="%(asctime)s - FROGGER - %(levelname)s - %(message)s")

VIEWER_DIR = Path(__file__).parent / "viewer"

# Keys an agent receives; anything else added to the state later stays viewer-only
# until it is listed here.
AGENT_KEYS = frozenset(
    {
        "width",
        "height",
        "frog_x",
        "frog_y",
        "lives",
        "score",
        "high_score",
        "game_over",
        "obstacles",
        "valid_actions",
    }
)


class FroggerGameServer(interface.GameInterface):
    """Frogger game server implementation using the AI Game Framework.

    One agent plays at a time; extra agents are ignored. The viewer receives
    `get_state()` (the world plus the agent identity); an agent receives
    `get_agent_state()`, the world filtered by `AGENT_KEYS`.
    """

    def __init__(self, fps: int = 30) -> None:
        """Creates the server.

        Args:
            fps: Simulation frames per second.
        """
        super().__init__(is_real_time=True, fps=fps, static_dirs=[str(VIEWER_DIR)])
        self.game = logic.Frogger(fps=fps)
        self.player_id: int | None = None
        self.identity: dict[str, Any] = {"name": "", "authors": []}

    async def on_player_connect(self, player_id: int) -> None:
        logging.info(f"Player {player_id} connected.")
        if self.player_id is None:
            self.player_id = player_id
            # Start the game automatically when the player connects
            self.state = interface.GameState.RUNNING
        else:
            logging.warning(f"Extra player {player_id} connected. Only one player supported.")

    async def on_player_disconnect(self, player_id: int) -> None:
        logging.info(f"Player {player_id} disconnected.")
        if self.player_id == player_id:
            self.player_id = None
            self.identity = {"name": "", "authors": []}
            self.state = interface.GameState.LOBBY
            self.game.reset_game()

    async def on_handshake(self, player_id: int, data: dict[str, Any]) -> None:
        """Keeps the name and authors of the playing agent for the viewer."""
        if player_id != self.player_id:
            return
        name = data.get("name")
        authors = data.get("authors")
        self.identity = {
            "name": name[:40] if isinstance(name, str) else "",
            "authors": [a[:60] for a in authors[:5] if isinstance(a, str)] if isinstance(authors, list) else [],
        }

    async def on_reset_sim(self) -> None:
        """Natively called by the framework when a RESET command is received."""
        self.game.reset_game()
        self.state = interface.GameState.LOBBY

    async def process_action(self, player_id: int, action: dict[str, Any]) -> None:
        logging.debug(f"Processing action from {player_id}: {action}")
        # System commands (start_sim, stop_sim, reset_sim) are handled by the framework.
        if self.state == interface.GameState.RUNNING and player_id == self.player_id:
            if action.get("action") == "move":
                direction = action.get("direction")
                if isinstance(direction, str):
                    self.game.move_frog(direction)

    async def tick(self, dt: float) -> None:
        if self.state == interface.GameState.RUNNING:
            self.game.update(dt)
            if self.game.game_over:
                logging.info("Game Over!")
                self.state = interface.GameState.LOBBY

    def _valid_actions(self) -> list[str]:
        """Directions that keep the frog inside the board."""
        g = self.game
        if g.game_over:
            return []
        moves = {
            "NORTH": g.frog_y < g.height - 1,
            "SOUTH": g.frog_y > 0,
            "WEST": g.frog_x > 0,
            "EAST": g.frog_x < g.width - 1,
        }
        return [name for name, ok in moves.items() if ok]

    def get_state(self) -> dict[str, Any]:
        """Full state for the viewer."""
        state = self.game.get_state()
        state["valid_actions"] = self._valid_actions()
        state["agent"] = self.identity
        return state

    def agent_mask(self, player_id: int) -> set[str] | None:
        """Allow-list of the keys an agent may see."""
        return set(AGENT_KEYS)

    def get_setup_payload(self) -> dict[str, Any]:
        return {"width": self.game.width, "height": self.game.height}


def main() -> None:
    """Parses the command line and runs the server until interrupted."""
    parser = argparse.ArgumentParser(description="Frogger Game Server")
    parser.add_argument("--host", type=str, default="0.0.0.0", help="Host address")
    parser.add_argument("--port", type=int, default=8765, help="Port to run on")
    args = parser.parse_args()
    aigf_main.run_app(FroggerGameServer(), host=args.host, port=args.port)


if __name__ == "__main__":
    main()
