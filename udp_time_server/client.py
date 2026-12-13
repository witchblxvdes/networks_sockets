"""Request the current time from a UDP server."""

import socket

HOST = "127.0.0.1"
PORT = 8000
BUFF_SIZE = 1024
TIME_COMMAND = b"TIME"
TIMEOUT = 5


def start_client() -> None:
    """Send a TIME request to the UDP server and display its response.

    Wait up to TIMEOUT seconds for a response.
    Handle network errors, timeouts and decoding errors.
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client_socket:
            client_socket.settimeout(TIMEOUT)
            client_socket.sendto(TIME_COMMAND, (HOST, PORT))

            try:
                message, addr = client_socket.recvfrom(BUFF_SIZE)
            except socket.timeout:
                print("Server response timed out.")
                return

            decoded_message = message.decode("utf-8")
            print(f"Current time: {decoded_message}")

    except UnicodeDecodeError:
        print("Failed to decode server response.")
    except OSError as error:
        print(f"Network error: {error}")
    except KeyboardInterrupt:
        print("\nClient stopped.")


if __name__ == "__main__":
    start_client()
