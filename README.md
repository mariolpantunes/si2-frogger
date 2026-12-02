# <img src="assets/logo.svg" alt="logo" width="128" height="128" align="middle"> SI2 - Frogger

SI2 - Frogger is a simulation platform for developing and testing autonomous agents in the classic game of Frogger. It is built on the [AI Game Framework](https://github.com/mariolpantunes/aigf) (`aigf`): a single Python process serves the game rules, the agent WebSocket and a real-time web viewer.

The objective is to guide the frog from the bottom row to the top row, crossing lanes of moving obstacles, without losing lives. The documentation is available on [GitHub Pages](https://mariolpantunes.github.io/si2-frogger/).

## Game Rules

* **Agents**: one agent plays at a time; extra agents are ignored.
* **Board**: a grid of `width` x `height` cells (11 x 9). Row `0` is the start, `frog_y` grows towards the goal.
* **Obstacles**: lanes 1-3 and 5-7 hold moving obstacles of four kinds (`small_fast`, `small_slow`, `large_fast`, `large_slow`). Touching one costs a life; lanes wrap around.
* **Lives and score**: 3 lives. Each new row gives 10 points, the middle checkpoint (row 4) sets the score of the lap to 50 and reaching the top row completes a lap (100 points per lap). The game ends when the lives reach 0.
* **Time**: the game is real-time (30 updates per second). After a move the frog has a short cooldown, so sending a move on every update is safe.

### State sent to the agent

On every update `deliberate(state)` receives a dictionary with:

* **`frog_x`** (float, column) and **`frog_y`** (int, row).
* **`lives`**, **`score`**, **`high_score`**, **`game_over`**, **`width`**, **`height`**.
* **`valid_actions`**: the directions that keep the frog on the board, a subset of `"NORTH"`, `"SOUTH"`, `"EAST"`, `"WEST"`.
* **`obstacles`**: list of dictionaries with `x` (left edge), `y` (lane), `width`, `speed` (cells per second, the sign is the direction), `type` and `variant`.

The agent receives only these keys; the viewer also gets the agent identity (`name`, `authors`).

### Actions

Return `"NORTH"`, `"SOUTH"`, `"EAST"` or `"WEST"` from `deliberate`, or `None` to stay. A direction outside `valid_actions` is dropped by the agent base class.

## Setup

1. **Install** (Python 3.10+, inside a virtual environment):
   ```bash
   python3 -m venv venv
   venv/bin/pip install -e .
   ```
2. **Start the server** (serves the viewer and the agents):
   ```bash
   venv/bin/python -m server.server
   ```
   * Viewer: `http://localhost:8765/`
   * Agents connect to `ws://localhost:8765/ws`
3. **Start an agent** in another terminal and watch it in the viewer:
   ```bash
   venv/bin/python -m agents.dummy_agent
   ```
   Use `python -m agents.manual_agent` to play with W/A/S/D. Every agent accepts `--uri ws://HOST:8765/ws`.

## Project Structure

* `server/`: the game.
    * `logic.py`: `Frogger`, the rules and the world state.
    * `server.py`: `FroggerGameServer`, the aigf server (`python -m server.server [--port P]`) with the viewer state and the per-agent state.
    * `viewer/`: the web viewer (HTML, CSS, JS) served by the framework at `/`.
* `agents/`: the Frogger agents.
    * `base_agent.py`: the base class with the communication layer (do not edit it).
    * `dummy_agent.py`: baseline that moves at random.
    * `manual_agent.py`: lets you play from the terminal.
    * `student_agent.py`: **template to copy and fill in**.
* `tests/`: unit tests of the game and of the server.
* `pyproject.toml`: dependencies and tool configuration.

## Development

Create a class that inherits from `BaseFroggerAgent`, set `NAME` and `AUTHORS` (shown in the viewer) and implement `deliberate`. For the API reference see the [documentation](https://mariolpantunes.github.io/si2-frogger/).

```python
from typing import Any

from agents.base_agent import BaseFroggerAgent


class MyAgent(BaseFroggerAgent):
    NAME = "My agent"
    AUTHORS = ["12345 - Ada Lovelace"]

    async def deliberate(self, state: dict[str, Any]) -> str | None:
        return "NORTH" if "NORTH" in state["valid_actions"] else None


if __name__ == "__main__":
    MyAgent.main()
```

Run the checks with `venv/bin/python -m unittest discover -s tests -t .`, `venv/bin/ruff check .` and `venv/bin/basedpyright`.

## Student Agents

Each group fills in this section and its `agents/student_agent.py` (or a renamed copy).

### Identification

| Field | Value |
| --- | --- |
| Group | _e.g. G07_ |
| Agent name | _same as `NAME` in the code_ |
| Agent file | _e.g. `agents/g07_agent.py`_ |

| Student number | Name | E-mail |
| --- | --- | --- |
| _TODO_ | _TODO_ | _TODO_ |
| _TODO_ | _TODO_ | _TODO_ |

### Agent idea

* **Strategy (2-3 sentences)**: _what does the agent do and why should it beat a random walker?_
* **Information used**: _`obstacles`, `frog_x`, `valid_actions`, ... and how_
* **Timing**: _how are the obstacle speeds and the move cooldown handled?_

### Results

| Agent | Runs | Mean score | Best score |
| --- | --- | --- | --- |
| Dummy | _TODO_ | _TODO_ | _TODO_ |

### Limitations and ideas for improvement

_TODO_

## Authors

* **Mário Antunes** - [mariolpantunes](https://github.com/mariolpantunes)

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
