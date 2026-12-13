"""Echo newline-terminated TCP messages from one local client at a time."""

import socket

HOST = "127.0.0.1"
PORT = 5000
BUFF_SIZE = 1024


def handle_client(conn: socket.socket) -> None:
    """Echo complete lines until the client disconnects.

    Args:
        conn: A connected TCP socket owned by start_server().

    Keep partial lines between reads. If the client disconnects before
    sending a newline, discard the unfinished line.

    Raises:
        OSError: If receiving data or sending a reply fails.
    """
    buffer = b""

    while True:
        data = conn.recv(BUFF_SIZE)
        if not data:
            return

        buffer += data
        while b"\n" in buffer:
            message, buffer = buffer.split(b"\n", 1)
            conn.sendall(message + b"\n")


def start_server() -> None:
    """Listen on HOST and PORT and serve clients sequentially.

    A failed client connection ends only that session. Stop the server
    on Ctrl+C or if the listening socket cannot be opened or used.
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
            server_socket.bind((HOST, PORT))
            server_socket.listen()
            print(f"Server listening on {HOST}:{PORT}")

            while True:
                try:
                    conn, addr = server_socket.accept()
                except ConnectionAbortedError:
                    print("Connection aborted before it could be accepted.")
                    continue

                try:
                    with conn:
                        print(f"Client connected: {addr}")
                        handle_client(conn)
                except ConnectionError as error:
                    print(f"Connection lost with {addr}: {error}")
                except OSError as error:
                    print(f"Socket error for {addr}: {error}")
                else:
                    print(f"Client disconnected: {addr}")

    except KeyboardInterrupt:
        print("\nServer stopped.")
    except OSError as error:
        print(f"Server error on {HOST}:{PORT}: {error}")


if __name__ == "__main__":
    start_server()
