"""Out-of-process simulation driver for the viewer.

``SimProcess`` runs a :class:`~eidolon.core.simulation.Simulation` inside a
separate :class:`multiprocessing.Process` so the viewer never blocks on a
tick. The viewer reads :class:`SnapshotView` objects produced by the worker
and sends control commands (pause, resume, step, inspect) through queues.
"""

from __future__ import annotations

from dataclasses import dataclass
from queue import Empty
import multiprocessing as mp

from eidolon.core.clock import SimulationClock
from eidolon.core.rng import RngStreams
from eidolon.core.simulation import Simulation
from eidolon.interface.snapshot_view import build_snapshot_view


@dataclass(frozen=True)
class SimReply:
    kind: str
    payload: object


def _sim_worker(world, agents, seed, config, command_queue, response_queue):
    simulation = Simulation(
        world=world,
        agents=list(agents),
        clock=SimulationClock(),
        seed=seed,
        config=config,
        rng_streams=RngStreams(seed),
    )
    paused = False
    running = True
    while running:
        try:
            command = command_queue.get(timeout=0.05)
        except Empty:
            continue
        if command is None:
            continue
        kind, arg = command
        if kind == "stop":
            running = False
            continue
        if kind == "pause":
            paused = True
            response_queue.put(SimReply("ack", None))
            continue
        if kind == "resume":
            paused = False
            response_queue.put(SimReply("ack", None))
            continue
        if kind == "step":
            for _ in range(int(arg)):
                if not paused:
                    simulation.step()
            response_queue.put(
                SimReply("snapshot", build_snapshot_view(simulation))
            )
            continue
        if kind == "inspect":
            response_queue.put(
                SimReply("inspect", _inspect_agent(simulation, arg))
            )
            continue
        if kind == "reproduce":
            result = simulation.run_reproduction_pass()
            response_queue.put(SimReply("reproduce", result))
            response_queue.put(
                SimReply("snapshot", build_snapshot_view(simulation))
            )
            continue


def _inspect_agent(simulation, agent_id):
    for agent in simulation.agents:
        if agent.id == agent_id:
            return {
                "id": agent.id,
                "x": agent.position.x,
                "y": agent.position.y,
                "energy": agent.energy,
                "hunger": agent.hunger,
                "age": agent.age,
                "alive": agent.alive,
            }
    return None

    return None


class SimProcess:
    def __init__(self, world, agents, seed, config) -> None:
        self._world = world
        self._agents = agents
        self._seed = seed
        self._config = config
        self._process: mp.Process | None = None
        self._command_queue: mp.Queue | None = None
        self._response_queue: mp.Queue | None = None
        self._latest_snapshot = None
        self._started = False

    def start(self) -> None:
        if self._started:
            return
        ctx = mp.get_context("spawn")
        self._command_queue = ctx.Queue()
        self._response_queue = ctx.Queue()
        self._process = ctx.Process(
            target=_sim_worker,
            args=(
                self._world,
                self._agents,
                self._seed,
                self._config,
                self._command_queue,
                self._response_queue,
            ),
        )
        self._process.start()
        self._started = True

    def _require_started(self) -> None:
        if not self._started:
            raise RuntimeError("SimProcess has not been started")

    def _await(self, expected_kind: str):
        if self._response_queue is None:
            raise RuntimeError("SimProcess has not been started")
        reply = self._response_queue.get()
        if reply.kind != expected_kind:
            raise RuntimeError(
                f"Expected {expected_kind!r} reply, got {reply.kind!r}"
            )
        return reply.payload

    def advance(self, n_ticks: int = 1):
        self._require_started()
        assert self._command_queue is not None
        self._command_queue.put(("step", n_ticks))
        snapshot = self._await("snapshot")
        self._latest_snapshot = snapshot
        return snapshot

    def pause(self) -> None:
        self._require_started()
        assert self._command_queue is not None
        self._command_queue.put(("pause", None))
        self._await("ack")

    def resume(self) -> None:
        self._require_started()
        assert self._command_queue is not None
        self._command_queue.put(("resume", None))
        self._await("ack")

    def read_snapshot(self):
        return self._latest_snapshot

    def inspect_agent(self, agent_id: int):
        self._require_started()
        assert self._command_queue is not None
        self._command_queue.put(("inspect", agent_id))
        return self._await("inspect")

    def run_reproduction_pass(self):
        self._require_started()
        assert self._command_queue is not None
        self._command_queue.put(("reproduce", None))
        result = self._await("reproduce")
        snapshot = self._await("snapshot")
        self._latest_snapshot = snapshot
        return result

    def stop(self) -> None:
        if not self._started:
            return
        try:
            assert self._command_queue is not None
            self._command_queue.put(("stop", None))
        except Exception:
            pass
        process = self._process
        if process is not None:
            process.join(timeout=5.0)
            if process.is_alive():
                process.terminate()
                process.join(timeout=5.0)
        self._started = False

    @property
    def is_alive(self) -> bool:
        return self._process is not None and self._process.is_alive()
