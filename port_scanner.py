#!/usr/bin/env python3
"""
Educational TCP port scanner.

Authorized targets for this assignment ONLY:
  - localhost / 127.0.0.1
  - scanme.nmap.org
"""

import argparse
import socket
import sys
import time
from datetime import datetime

ALLOWED_HOSTS = {"localhost", "127.0.0.1", "scanme.nmap.org"}
TIMEOUT = 1.0   # Seconds to wait per port
DELAY = 0.1     # Polite delay between attempts (rate limiting)
COMMON_PORTS = [21, 22, 23, 25, 53, 80, 110, 143, 443, 3306, 8080]


def validate_host(host):
    """Reject any host not authorized for this assignment."""
    if host.lower() not in ALLOWED_HOSTS:
        raise ValueError(
            f"'{host}' is not authorized. Allowed: {', '.join(sorted(ALLOWED_HOSTS))}"
        )
    return host


def validate_port(value):
    """Convert to int and ensure it is a valid TCP port (1-65535)."""
    try:
        port = int(value)
    except ValueError:
        raise ValueError(f"'{value}' is not a valid port number")
    if not 1 <= port <= 65535:
        raise ValueError(f"Port {port} is out of range (1-65535)")
    return port


def parse_ports(port_arg):
    """
    Parse a port specification into a list of ports.
    Accepts: 'common', a range like '1-100', or a list like '22,80,443'.
    """
    if port_arg == "common":
        return COMMON_PORTS

    if "-" in port_arg:
        parts = port_arg.split("-")
        if len(parts) != 2:
            raise ValueError(f"Invalid range format: '{port_arg}'")
        start, end = validate_port(parts[0]), validate_port(parts[1])
        if start > end:
            raise ValueError(f"Range start ({start}) is greater than end ({end})")
        return list(range(start, end + 1))

    return [validate_port(p) for p in port_arg.split(",")]


def scan_port(host, port):
    """
    Attempt a TCP connection to one port.
    connect_ex returns 0 on success, an error code otherwise,
    so no exception handling is needed for closed ports.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(TIMEOUT)
    try:
        return sock.connect_ex((host, port)) == 0
    except socket.timeout:
        return False
    finally:
        sock.close()


def scan(host, ports):
    """Scan the given ports and return a list of open ports."""
    # Resolve the host first so unreachable/unknown hosts fail fast
    try:
        ip = socket.gethostbyname(host)
    except socket.gaierror:
        raise ConnectionError(f"Cannot resolve host '{host}'")

    print("=" * 55)
    print(f"Target:     {host} ({ip})")
    print(f"Ports:      {len(ports)} to scan")
    print(f"Started:    {datetime.now():%Y-%m-%d %H:%M:%S}")
    print("=" * 55)

    open_ports = []
    start_time = time.time()

    for port in ports:
        if scan_port(ip, port):
            try:
                service = socket.getservbyport(port, "tcp")
            except OSError:
                service = "unknown"
            print(f"Port {port:<5} OPEN    ({service})")
            open_ports.append(port)
        else:
            print(f"Port {port:<5} closed/filtered")
        time.sleep(DELAY)

    elapsed = time.time() - start_time
    print("-" * 55)
    print(f"Scan complete in {elapsed:.2f}s")
    print(f"Finished:   {datetime.now():%Y-%m-%d %H:%M:%S}")
    print(f"Open ports: {open_ports if open_ports else 'none'}")
    return open_ports


def main():
    parser = argparse.ArgumentParser(description="Simple educational port scanner")
    parser.add_argument("host", help="Target: localhost, 127.0.0.1, or scanme.nmap.org")
    parser.add_argument(
        "-p", "--ports", default="common",
        help="'common', a range (1-100), or a list (22,80,443). Default: common",
    )
    args = parser.parse_args()

    try:
        host = validate_host(args.host)
        ports = parse_ports(args.ports)
        scan(host, ports)
    except (ValueError, ConnectionError) as e:
        print(f"[!] Error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n[*] Scan interrupted by user")
        sys.exit(1)


if __name__ == "__main__":
    main()