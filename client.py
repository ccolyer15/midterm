#!/usr/bin/env python3
"""Simple TCP client that connects to the echo server."""

import socket
import sys

HOST = "127.0.0.1"
PORT = 65432
BUFFER_SIZE = 1024
TIMEOUT = 5  # Seconds to wait before giving up on connecting


def main():
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.settimeout(TIMEOUT)

    try:
        print(f"[*] Connecting to {HOST}:{PORT}...")
        client_socket.connect((HOST, PORT))
        print("[+] Connected to server")
        print("[*] Type a message and press Enter. Type 'quit' to exit.")

        while True:
            message = input("You: ").strip()
            if not message:
                continue

            client_socket.sendall(message.encode("utf-8"))

            response = client_socket.recv(BUFFER_SIZE)
            if not response:
                print("[!] Server closed the connection")
                break
            print(f"Server: {response.decode('utf-8')}")

            if message.lower() == "quit":
                break

    except ConnectionRefusedError:
        # This is the "server not running" test case
        print(f"[!] Connection refused: no server listening on {HOST}:{PORT}")
        sys.exit(1)
    except socket.timeout:
        print("[!] Connection timed out")
        sys.exit(1)
    except (ConnectionResetError, BrokenPipeError):
        print("[!] Connection lost")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n[*] Interrupted by user")
    finally:
        client_socket.close()
        print("[*] Connection closed")


if __name__ == "__main__":
    main()