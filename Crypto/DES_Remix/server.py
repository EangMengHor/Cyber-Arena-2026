#!/usr/bin/env python3

import asyncio
import os
import secrets
from Crypto.Cipher import DES
from Crypto.Util.Padding import pad

SEED_BITS = int(os.environ.get("DESREMIX_BITS", "26")) 
HOST, PORT = "0.0.0.0", 1340
IDLE_TIMEOUT = 30 


def adjust_key(key8: bytes) -> bytes:
    out = bytearray()
    for b in key8:
        b7 = b & 0xFE
        ones = bin(b7).count("1")
        out.append(b7 | (ones % 2 == 0))
    return bytes(out)


def key_from_seed(seed: int) -> bytes:
    raw = bytearray(8)
    for i in range(8):
        raw[7 - i] = ((seed >> (7 * i)) & 0x7F) << 1
    return adjust_key(bytes(raw))


def load_flag() -> bytes:
    f = os.environ.get("FLAG")
    if f:
        return f.encode()
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        return open(os.path.join(here, "flag.txt")).read().strip().encode()
    except OSError:
        return b"MPTC{local_test_flag}"


FLAG = load_flag()


def double_des(pt: bytes, k1: bytes, k2: bytes) -> bytes:
    e1 = DES.new(k1, DES.MODE_ECB)
    e2 = DES.new(k2, DES.MODE_ECB)
    return e2.encrypt(e1.encrypt(pad(pt, 8)))


async def handle(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
    # fresh keys per connection
    k1 = key_from_seed(secrets.randbits(SEED_BITS))
    k2 = key_from_seed(secrets.randbits(SEED_BITS))

    async def send(s: str):
        writer.write(s.encode())
        await writer.drain()

    async def line() -> str:
        data = await asyncio.wait_for(reader.readline(), IDLE_TIMEOUT)
        if not data:
            raise asyncio.IncompleteReadError(b"", None)
        return data.decode("latin1").strip()

    try:
        await send("== DES Remix ==\n")
        await send("one DES was deprecated, so I stacked TWO. double the keys, double the security.\n")
        while True:
            await send("\n1. encrypt the flag\n2. encrypt your own message (hex)\n3. exit\n> ")
            opt = await line()
            if opt == "1":
                await send(double_des(FLAG, k1, k2).hex() + "\n")
            elif opt == "2":
                await send("hex > ")
                try:
                    m = bytes.fromhex(await line())
                except ValueError:
                    await send("bad hex\n")
                    continue
                if not m:
                    await send("empty\n")
                    continue
                await send(double_des(m, k1, k2).hex() + "\n")
            elif opt == "3":
                await send("bye\n")
                break
            else:
                await send("?\n")
    except (asyncio.TimeoutError, asyncio.IncompleteReadError, ConnectionError):
        pass
    finally:
        try:
            writer.close()
        except Exception:
            pass


async def main():
    server = await asyncio.start_server(handle, HOST, PORT)
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())
