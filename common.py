import struct

QUERIES = [
    "What is the average moisture inside our kitchen fridges in the past hours, week and month?",
    "What is the average water consumption per cycle across our smart dishwashers in the past hour, week and month?",
    "Which house consumed more electricity in the past 24 hours, and by how much?",
]


def normalize(text: str) -> str:
    return " ".join(text.lower().split())


def match_query(text: str):
    cleaned = normalize(text)
    for i, q in enumerate(QUERIES):
        if cleaned == normalize(q):
            return i
    return None


def _recv_exact(sock, n):
    buf = b""
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("connection closed")
        buf += chunk
    return buf


def send_msg(sock, text: str):
    data = text.encode("utf-8")
    sock.sendall(struct.pack("!I", len(data)) + data)


def recv_msg(sock) -> str:
    (length,) = struct.unpack("!I", _recv_exact(sock, 4))
    return _recv_exact(sock, length).decode("utf-8")