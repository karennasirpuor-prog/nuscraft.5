"""Small experimental direct TCP multiplayer for a trusted local network."""
from __future__ import annotations

import json
import queue
import socket
import threading
from typing import Any


class LanSession:
    def __init__(self):
        self.server = None
        self.peer = None
        self.incoming: queue.Queue[dict[str,Any]] = queue.Queue()
        self.running = False
        self.role = "offline"
        self.status = "آفلاین"

    @staticmethod
    def local_ip() -> str:
        probe = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        try:
            probe.connect(("192.0.2.1",80))
            return probe.getsockname()[0]
        except OSError:
            return "127.0.0.1"
        finally:
            probe.close()

    def _attach(self, conn: socket.socket) -> None:
        self.peer = conn
        self.peer.settimeout(1.0)
        self.running = True
        threading.Thread(target=self._reader,daemon=True).start()
        self.status = "اتصال LAN برقرار شد"

    def host(self, port: int = 47825) -> str:
        self.close()
        self.server = socket.socket(socket.AF_INET,socket.SOCK_STREAM)
        self.server.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
        self.server.bind(("0.0.0.0",port))
        self.server.listen(1)
        self.role = "host"
        self.status = f"منتظر هم‌بازی؛ IP: {self.local_ip()}  Port: {port}"
        def accept_one():
            try:
                conn,_ = self.server.accept()
                if self.server:
                    self._attach(conn)
            except OSError:
                pass
        threading.Thread(target=accept_one,daemon=True).start()
        return self.status

    def join(self, address: str, port: int = 47825) -> str:
        self.close()
        conn = socket.create_connection((address,port),timeout=5)
        self.role = "client"
        self._attach(conn)
        return self.status

    def _reader(self) -> None:
        buffer = b""
        while self.running and self.peer:
            try:
                data = self.peer.recv(4096)
                if not data:
                    break
                buffer += data
                while b"\n" in buffer:
                    line,buffer = buffer.split(b"\n",1)
                    try:
                        self.incoming.put(json.loads(line.decode("utf-8")))
                    except (ValueError,UnicodeDecodeError):
                        continue
            except socket.timeout:
                continue
            except OSError:
                break
        self.status = "ارتباط LAN قطع شد"
        self.running = False

    def send(self, payload: dict[str,Any]) -> None:
        if not self.peer or not self.running:
            return
        try:
            self.peer.sendall((json.dumps(payload,separators=(",",":"))+"\n").encode("utf-8"))
        except OSError:
            self.status = "ارسال ناموفق بود"
            self.running = False

    def poll(self) -> list[dict[str,Any]]:
        result = []
        while True:
            try:
                result.append(self.incoming.get_nowait())
            except queue.Empty:
                return result

    def close(self) -> None:
        self.running = False
        for item in (self.peer,self.server):
            try:
                if item:
                    item.close()
            except OSError:
                pass
        self.peer = None
        self.server = None
        self.role = "offline"
        self.status = "آفلاین"
