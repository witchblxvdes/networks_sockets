"""Return the current local time in response to UDP requests."""

import socket
from datetime import datetime

HOST = "127.0.0.1"
PORT = 8000
BUFF_SIZE = 1024


def start_server() -> None:
    """Listen for UDP requests and return the current server time.

    Accept the TIME command regardless of letter case and surrounding
    whitespace. Return an error message for unknown commands.
    Continue processing requests until interrupted by the user.
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server_socket:
            server_socket.bind((HOST, PORT))
            print(f"UDP server started on {HOST}:{PORT}")

            while True:
                message, addr = server_socket.recvfrom(BUFF_SIZE)

                try:
                    decoded_message = message.decode("utf-8")
                    print(f"Received message {decoded_message} from {addr}")

                    if decoded_message.lower().strip() == "time":
                        response = datetime.now().strftime("%H:%M:%S")
                    else:
                        response = "Unknown command"

                except UnicodeDecodeError:
                    response = "Invalid message encoding"

                try:
                    server_socket.sendto(response.encode("utf-8"), addr)
                except OSError as error:
                    print(f"Failed to send response to {addr}: {error}")

    except KeyboardInterrupt:
        print("\nServer stopped.")
    except OSError as error:
        print(f"Server error: {error}")


if __name__ == "__main__":
    start_server()
