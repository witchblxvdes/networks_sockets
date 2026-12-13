"""Resolve a host and check whether one TCP service accepts connections."""

import socket

TIMEOUT = 5


def check_service(host: str, port: int) -> bool:
    """Try the resolved addresses in order until a TCP connection succeeds."""
    try:
        results = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except (socket.gaierror, UnicodeError) as error:
        print(f"Name resolution failed: {error}")
        return False

    addresses = {}
    for family, _, _, _, address in results:
        addresses[address] = family

    for address in addresses:
        print(f"IP address: {address[0]}")

    for address, family in addresses.items():
        try:
            with socket.socket(family, socket.SOCK_STREAM) as conn:
                conn.settimeout(TIMEOUT)
                conn.connect(address)
                print(f"TCP connection succeeded on {address[0]}, port {port}.")
                return True
        except ConnectionRefusedError:
            print(f"{address[0]}: connection refused.")
        except socket.timeout:
            print(f"{address[0]}: connection timed out.")
        except OSError as error:
            print(f"{address[0]}: {error}")

    return False


def main() -> None:
    """Read a host and a port, validate them and run the check."""
    host = input("Domain or IP address: ").strip()
    if not host:
        print("Host cannot be empty.")
        return

    try:
        port = int(input("TCP port: "))
    except ValueError:
        print("Port must be an integer.")
        return

    if not 1 <= port <= 65535:
        print("Port must be between 1 and 65535.")
        return

    if not check_service(host, port):
        print("Could not establish a TCP connection.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nCheck cancelled.")
