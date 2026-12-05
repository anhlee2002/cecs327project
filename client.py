import ipaddress
import socket
import sys

from common import QUERIES, match_query, recv_msg, send_msg

REJECT = "Sorry, this query cannot be processed. Please try one of the supported queries."


def main():
    if len(sys.argv) != 3:
        print("Usage: python client.py <server_ip> <server_port>")
        sys.exit(1)
    ip, port_text = sys.argv[1], sys.argv[2]
    try:
        ipaddress.ip_address(ip)
    except ValueError:
        print(f"Error: '{ip}' is not a valid IP address.")
        sys.exit(1)
    try:
        port = int(port_text)
        if not 1 <= port <= 65535:
            raise ValueError
    except ValueError:
        print(f"Error: '{port_text}' is not a valid port (1-65535).")
        sys.exit(1)

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(5)
    try:
        sock.connect((ip, port))
    except socket.timeout:
        print("Error: connection timed out. Check the IP address and port number.")
        sys.exit(1)
    except ConnectionRefusedError:
        print("Error: connection refused. Is the server running, and is the port correct?")
        sys.exit(1)
    except OSError as e:
        print(f"Error: could not connect to {ip}:{port} ({e}).")
        sys.exit(1)
    sock.settimeout(None)

    print(f"Connected to {ip}:{port}.\n")
    print("Supported queries:")
    for i, q in enumerate(QUERIES, 1):
        print(f"  {i}. {q}")

    try:
        while True:
            text = input("\nEnter a query (or 'quit' to exit): ").strip()
            if text.lower() == "quit":
                break
            if match_query(text) is None:
                print(REJECT)
                continue
            send_msg(sock, text)
            print("\n" + recv_msg(sock))
    except (ConnectionError, BrokenPipeError):
        print("Error: connection to the server was lost.")
    except (KeyboardInterrupt, EOFError):
        print("\nExiting.")
    finally:
        sock.close()
        print("Connection closed.")


if __name__ == "__main__":
    main()