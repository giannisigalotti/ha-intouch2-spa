"""A simulated spa from geckolib, answering on this machine only.

The simulator replays a snapshot recorded from a real inYJ board (the same
family as Gianni's spa) and speaks the real UDP protocol on port 10022, so
the integrations under test run their real geckolib code against it.
"""

from __future__ import annotations

from collections.abc import Generator
from pathlib import Path

from geckolib.utils.simulator import SPA_IDENTIFIER, GeckoSimulator
import pytest

SNAPSHOTS = Path(__file__).parent / "snapshots"
INYJ_SNAPSHOT = SNAPSHOTS / "inYJ-all-off.snapshot"

SIM_ADDRESS = "127.0.0.1"
SIM_ID = SPA_IDENTIFIER.decode()
SIM_NAME = "Sim spa"


def _command(sim: GeckoSimulator, line: str) -> None:
    """Run a simulator command and wait for it in the simulator thread."""
    sim.onecmd(sim.precmd(line))
    sim.queue.join()


@pytest.fixture
def simulator(socket_enabled: None) -> Generator[GeckoSimulator]:
    """Start the simulated spa for one test, stop it afterwards."""
    sim = GeckoSimulator()
    try:
        _command(sim, f"load {INYJ_SNAPSHOT}")
        _command(sim, "start")
        _command(sim, f"name {SIM_NAME}")
        yield sim
    finally:
        _command(sim, "stop")
        sim.stop_event.set()
        sim.thread.join(10)
