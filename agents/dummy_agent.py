"""Random walker: moves in a random valid direction."""

import random
from typing import Any

from agents.base_agent import BaseFroggerAgent


class DummyAgent(BaseFroggerAgent):
    """Baseline agent that ignores the obstacles."""

    NAME = "Dummy"
    AUTHORS = ["SI2 teaching staff"]

    async def deliberate(self, state: dict[str, Any]) -> str | None:
        actions = state["valid_actions"]
        return random.choice(actions) if actions else None


if __name__ == "__main__":
    DummyAgent.main()
