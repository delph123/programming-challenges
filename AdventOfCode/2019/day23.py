from libs import *
from intcode import AsyncIntCode
import asyncio
import sys

# Parse input

program = [int(n) for n in read("input").split(",")]

if read.from_example:
    print_error("No example for this day.")
    sys.exit(0)

# Part 1


class ComputerNetwork:
    def __init__(self, number_of_computers, wait_time=1):
        self.wait_time = wait_time
        self.computers = [Computer(self, i) for i in range(number_of_computers)]
        self.natcomputer = NATComputer(self)

    def get(self, n: int):
        if n == 255:
            return self.natcomputer
        else:
            return self.computers[n]

    async def boot_all(self):
        async with asyncio.TaskGroup() as self.tg:
            for c in self.computers:
                self.tg.create_task(c.boot())
            self.tg.create_task(self.natcomputer.boot())

    def startup(self):
        asyncio.run(self.boot_all())

    def shutdown(self):
        self.tg.cancel()


class Computer:
    def __init__(self, network: ComputerNetwork, address):
        self.network = network
        self.wait_time = network.wait_time
        self.address = address
        self.started = False
        self.idle = False
        self.paquet_queue = deque()
        self.runner = AsyncIntCode(program, aiter(self)).runner()

    def __aiter__(self):
        return self

    async def __anext__(self):
        if not self.started:
            self.started = True
            return self.address
        if len(self.paquet_queue) == 0:
            self.idle = True
            await asyncio.sleep(self.wait_time)
            return -1
        else:
            self.idle = False
            return self.paquet_queue.popleft()

    async def boot(self):
        i = 0
        batch = [None] * 3
        async for v in self.runner:
            batch[i % 3] = v
            i += 1
            if i % 3 == 0:
                dest, x, y = batch
                # print(f"Sending ({x}, {y}) from {self.address} to {dest}")
                self.network.get(dest).accept(x, y)
        print("END")

    def accept(self, x, y):
        self.paquet_queue.extend([x, y])


class NATComputer:
    def __init__(self, network: ComputerNetwork):
        self.network = network
        self.wait_time = network.wait_time
        self.last_paquet = None
        self.last_y_sent = None

    async def boot(self):
        while True:
            await asyncio.sleep(self.wait_time)
            if all(
                self.network.get(i).idle and len(self.network.get(i).paquet_queue) == 0
                for i in range(50)
            ):
                # print("Network is IDLE")
                if self.last_paquet[1] == self.last_y_sent:
                    part_two(self.last_y_sent)
                    self.network.shutdown()
                self.last_y_sent = self.last_paquet[1]
                self.network.get(0).accept(*self.last_paquet)

    def accept(self, x, y):
        if self.last_paquet is None:
            part_one(y)
        self.last_paquet = (x, y)


ComputerNetwork(50, 0.0001).startup()
