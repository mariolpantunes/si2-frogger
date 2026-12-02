"""Student agent template: copy this file, fill in your identification and strategy.

Run it (server already running) with `python -m agents.student_agent`.
Document your idea in the "Student Agents" section of the README.
"""

import random
from typing import Any

from agents.base_agent import BaseFroggerAgent


class StudentFroggerAgent(BaseFroggerAgent):
    """TODO: describe your strategy in one sentence."""

    # --- Identification (shown in the viewer) -------------------------------
    NAME = "TODO agent name"
    AUTHORS = ["TODO nmec - Full Name"]

    async def deliberate(self, state: dict[str, Any]) -> str | None:
        """Chooses the next move.

        Useful keys of `state`: `frog_x`, `frog_y`, `lives`, `score`,
        `valid_actions` and `obstacles` (each with `x`, `y`, `width`, `speed`).
        See `BaseFroggerAgent.deliberate` for the full list.

        Args:
            state: The world as seen by the agent.

        Returns:
            `"NORTH"`, `"SOUTH"`, `"EAST"`, `"WEST"` or `None` to stay.
        """
        # TODO: replace the random baseline with your strategy.
        actions = state["valid_actions"]
        return random.choice(actions) if actions else None


if __name__ == "__main__":
    StudentFroggerAgent.main()
