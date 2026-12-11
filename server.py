#!/usr/bin/env python3
"""Simple TCP echo server demonstrating basic socket handling."""

import socket
import sys

HOST = "127.0.0.1"  # Loopback only, so the server isn't exposed to the network
PORT = 65432        # Non-privileged port (>1023)
BUFFER_SIZE = 1024


def main():
    # AF_INET = IPv4, SOCK_STREAM = TCP
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        # Allow quick restart without "Address already in use" errors
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((HOST, PORT))
        server_socket.listen(1)
        print(f"[*] Server listening on {HOST}:{PORT}")
        print("[*] Press Ctrl+C to stop the server")

        while True:
            conn, addr = server_socket.accept()
            print(f"[+] Connection established from {addr[0]}:{addr[1]}")
            handle_client(conn)

    except OSError as e:
        print(f"[!] Socket error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n[*] Server shutting down...")
    finally:
        server_socket.close()
        print("[*] Server socket closed")


def handle_client(conn):
    """Receive messages from a client and send back responses."""
    # 'with' guarantees the connection is closed even if an error occurs
    with conn:
        while True:
            try:
                data = conn.recv(BUFFER_SIZE)
            except ConnectionResetError:
                print("[!] Client disconnected unexpectedly")
                break

            # An empty bytes object means the client closed the connection
            if not data:
                print("[-] Client disconnected cleanly")
                break

            message = data.decode("utf-8").strip()
            print(f"[<] Received: {message}")

            if message.lower() == "quit":
                conn.sendall(b"Goodbye!")
                print("[-] Client requested disconnect")
                break

            response = f"Server received: {message}"
            conn.sendall(response.encode("utf-8"))
            print(f"[>] Sent: {response}")


if __name__ == "__main__":
    main()