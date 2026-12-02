__author__ = "Mário Antunes"
__version__ = "1.0.0"
__email__ = "mario.antunes@ua.pt"
__status__ = "Development"

import asyncio
import unittest

from aigf.interface import GameState
from aigf.main import find_static_file

from agents.base_agent import BaseFroggerAgent
from server.server import AGENT_KEYS, FroggerGameServer


class TestServerViews(unittest.IsolatedAsyncioTestCase):
    async def test_viewer_files_are_served(self) -> None:
        dirs = FroggerGameServer().static_dirs or []
        self.assertIsNotNone(find_static_file("/index.html", dirs))
        self.assertIsNotNone(find_static_file("/aigf/framework.js", dirs))
        self.assertIsNone(find_static_file("/pyproject.toml", dirs))

    async def test_agent_view_is_the_allow_list(self) -> None:
        server = FroggerGameServer()
        await server.on_player_connect(1)
        await server.on_handshake(1, {"name": "Bot", "authors": ["a", 3]})
        view = server.get_agent_state(1)
        self.assertEqual(set(view), set(AGENT_KEYS))
        self.assertNotIn("agent", view)
        self.assertEqual(server.get_state()["agent"], {"name": "Bot", "authors": ["a"]})

    async def test_valid_actions_follow_the_board_edges(self) -> None:
        server = FroggerGameServer()
        await server.on_player_connect(1)
        self.assertNotIn("SOUTH", server.get_agent_state(1)["valid_actions"])
        server.game.game_over = True
        self.assertEqual(server.get_agent_state(1)["valid_actions"], [])

    async def test_only_the_first_agent_plays(self) -> None:
        server = FroggerGameServer()
        await server.on_player_connect(1)
        await server.on_player_connect(2)
        y = server.game.frog_y
        await server.process_action(2, {"action": "move", "direction": "NORTH"})
        self.assertEqual(server.game.frog_y, y)
        await server.on_player_disconnect(1)
        self.assertEqual(server.state, GameState.LOBBY)


class Walker(BaseFroggerAgent):
    async def deliberate(self, state: dict) -> str | None:
        return "UP" if state["frog_y"] else "NORTH"


class TestAgentBase(unittest.TestCase):
    def test_invalid_direction_is_not_sent(self) -> None:
        agent = Walker()
        state = {"game_over": False, "valid_actions": ["NORTH"], "frog_y": 1}
        self.assertIsNone(asyncio.run(agent._on_update(state)))
        state["frog_y"] = 0
        self.assertEqual(asyncio.run(agent._on_update(state)), "NORTH")
        state["game_over"] = True
        self.assertIsNone(asyncio.run(agent._on_update(state)))


if __name__ == "__main__":
    unittest.main()
