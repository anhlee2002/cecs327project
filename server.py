import socket
import sys

from cache import QueryCache
from common import match_query, recv_msg, send_msg
from queries import HANDLERS

HOST = "0.0.0.0"


cache = QueryCache()


def handle_request(text):
    idx = match_query(text)
    if idx is None:
        return "Sorry, this query cannot be processed. Please try one of the supported queries."

    hit = cache.get(idx)
    if hit is not None:
        answer, age = hit
        print(f"Cache HIT for query {idx + 1} ({cache.stats()})")
        return f"{answer}\n[served from cache, computed {age:.0f}s ago]"

    print(f"Cache MISS for query {idx + 1}: querying databases")
    try:
        answer = HANDLERS[idx]()
    except Exception as e:  # keep the server alive; never cache errors
        return f"Server error while processing query: {e}"
    cache.put(idx, answer)
    return answer


def main():
    if len(sys.argv) != 2:
        print("Usage: python server.py <port>")
        sys.exit(1)
    try:
        port = int(sys.argv[1])
        if not 1024 <= port <= 65535:
            raise ValueError
    except ValueError:
        print("Error: port must be a whole number between 1024 and 65535.")
        sys.exit(1)

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        server.bind((HOST, port))
    except OSError as e:
        print(f"Error: could not bind to port {port}: {e}")
        sys.exit(1)
    server.listen(5)
    print(f"Server is listening on port {port}. Press Ctrl+C to stop.")

    try:
        while True:
            conn, addr = server.accept()
            print(f"Client connected: {addr[0]}:{addr[1]}")
            try:
                while True:
                    query = recv_msg(conn)
                    print(f"Received: {query}")
                    send_msg(conn, handle_request(query))
            except (ConnectionError, ConnectionResetError):
                pass
            finally:
                conn.close()
                print(f"Client disconnected: {addr[0]}:{addr[1]}")
    except KeyboardInterrupt:
        print("\nServer shutting down.")
    finally:
        server.close()


if __name__ == "__main__":
    main()