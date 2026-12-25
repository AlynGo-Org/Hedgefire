"""A stand-in for one of RustDesk's TCP tunnels on this PC, for tests that must not touch the player's own.

It behaves as RustDesk 1.5.5 does (docs/rustdesk-play.md): it accepts on a local port at once and only then reaches
for the other PC, dials `localhost` there, leaves Windows' small-packet delay on, and closes the connection when nobody
answers. A line's delay, jitter and stalls keep the order of the bytes, as TCP does over a bad line.
"""
from __future__ import annotations

import asyncio
import random
import socket
import threading
import time


class Tunnel:
    """127.0.0.1:listen carried to localhost:target, each byte `one_way` seconds late, up to `jitter` more on average,
    and about every `stall_every` seconds nothing at all for up to `stall` seconds.

    `attempts` holds the moment (time.monotonic) of every connection anyone made to it."""

    def __init__(self, listen: int, target: int, one_way: float = 0, jitter: float = 0, stall_every: float = 0, stall: float = 0):
        self.listen, self.target = listen, target
        self.one_way, self.jitter, self.stall_every, self.stall = one_way, jitter, stall_every, stall
        self.attempts: list[float] = []
        self._cut_until = 0.0
        self._quiet_until = 0.0
        self._flowing = threading.Event()  # read by the loop's thread only through is_set
        self._flowing.set()
        self._pairs: set[tuple[asyncio.StreamWriter, asyncio.StreamWriter]] = set()
        self._random = random.Random(listen)
        self._loop = asyncio.new_event_loop()
        self._thread = threading.Thread(target=self._loop.run_forever, daemon=True, name=f'tunnel {listen}')

    def __enter__(self) -> 'Tunnel':
        self._thread.start()
        self._call(self._start())
        return self

    def __exit__(self, *_exc) -> None:
        self._call(self._stop())
        self._loop.call_soon_threadsafe(self._loop.stop)
        self._thread.join(10)
        self._loop.close()

    def cut(self, seconds: float | None = None) -> None:
        """Lose the internet: every connection breaks, and a new one is closed, until restore() or for `seconds`."""
        self._cut_until = float('inf') if seconds is None else time.monotonic() + seconds
        self._call(self._break_all())

    def restore(self) -> None:
        self._cut_until = 0.0

    def hold(self, on: bool) -> None:
        """Stop taking bytes from either side, without closing anything: a tunnel that died without a word."""
        (self._flowing.clear if on else self._flowing.set)()

    @property
    def open(self) -> int:
        return len(self._pairs)

    def _call(self, work):
        return asyncio.run_coroutine_threadsafe(work, self._loop).result(30)

    async def _start(self) -> None:
        door = socket.socket()
        door.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # as RustDesk opens it
        door.bind(('127.0.0.1', self.listen))
        self._server = await asyncio.start_server(self._accepted, sock=door)
        if self.stall_every:
            self._weather = asyncio.create_task(self._stalls())  # kept, or the loop would forget it

    async def _stop(self) -> None:
        self._server.close()
        await self._break_all()
        left = asyncio.all_tasks() - {asyncio.current_task()}
        for task in left:
            task.cancel()
        await asyncio.gather(*left, return_exceptions=True)

    async def _break_all(self) -> None:
        for pair in list(self._pairs):
            for writer in pair:
                writer.transport.abort()

    async def _stalls(self) -> None:
        while True:
            await asyncio.sleep(self._random.expovariate(1 / self.stall_every))
            self._quiet_until = time.monotonic() + self._random.uniform(self.stall / 7, self.stall)

    async def _accepted(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        self.attempts.append(time.monotonic())
        await asyncio.sleep(2 * self.one_way)  # RustDesk accepts first and signs in at the other PC after that
        if time.monotonic() < self._cut_until:
            writer.transport.abort()
            return
        try:
            far_reader, far_writer = await asyncio.wait_for(asyncio.open_connection('localhost', self.target), 3)
        except (OSError, TimeoutError):
            writer.transport.abort()  # nobody waits there: the friend's game is not running
            return
        for side in (writer, far_writer):
            side.get_extra_info('socket').setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 0)
        pair = (writer, far_writer)
        self._pairs.add(pair)
        ways = [asyncio.create_task(self._carry(reader, far_writer)), asyncio.create_task(self._carry(far_reader, writer))]
        try:
            await asyncio.wait(ways, return_when=asyncio.FIRST_COMPLETED)
        finally:
            for way in ways:
                way.cancel()
            self._pairs.discard(pair)
            for side in pair:
                side.transport.abort()

    async def _carry(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        line: asyncio.Queue[tuple[float, bytes]] = asyncio.Queue()
        delivery = asyncio.create_task(self._deliver(line, writer))
        try:
            while True:
                while not self._flowing.is_set():
                    await asyncio.sleep(0.05)
                data = await reader.read(16384)
                late = self.one_way + (self._random.expovariate(1 / self.jitter) if self.jitter else 0)
                line.put_nowait((time.monotonic() + late, data))
                if not data:
                    await delivery
                    return
        except (ConnectionError, OSError):
            return
        finally:
            delivery.cancel()

    async def _deliver(self, line: asyncio.Queue[tuple[float, bytes]], writer: asyncio.StreamWriter) -> None:
        last = 0.0
        while True:
            due, data = await line.get()
            last = max(last, due, self._quiet_until)
            await asyncio.sleep(max(0.0, last - time.monotonic()))
            if not data:
                return
            writer.write(data)
            await writer.drain()
