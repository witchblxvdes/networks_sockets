"""Run a local TCP chat with one thread per client."""

import socket
import threading

HOST = "127.0.0.1"
PORT = 5002
MAX_LINE = 8192

clients = {}
clients_lock = threading.Lock()


def broadcast(text: str, sender: socket.socket) -> None:
    """Send one complete line to every other client."""
    data = (text + "\n").encode("utf-8")

    with clients_lock:
        recipients = list(clients.items())

    for conn, send_lock in recipients:
        if conn is sender:
            continue
        try:
            with send_lock:
                conn.sendall(data)
        except OSError:
            continue


def handle_client(conn: socket.socket, addr: tuple) -> None:
    """Read the nickname first, then forward complete chat messages."""
    name = ""
    with conn:
        try:
            with conn.makefile("rb") as stream:
                first_line = stream.readline(MAX_LINE)
                name = first_line.decode("utf-8").strip()

                if not first_line.endswith(b"\n") or not 1 <= len(name) <= 24:
                    conn.sendall(b"Invalid nickname. Use 1 to 24 characters.\n")
                    return

                with clients_lock:
                    clients[conn] = threading.Lock()

                print(f"{name} connected from {addr}")
                broadcast(f"{name} joined the chat.", conn)

                while True:
                    line = stream.readline(MAX_LINE + 1)
                    if not line:
                        break
                    if len(line) > MAX_LINE or not line.endswith(b"\n"):
                        break

                    message = line.decode("utf-8").rstrip("\r\n")
                    if message.strip():
                        broadcast(f"{name}: {message}", conn)

        except (OSError, UnicodeDecodeError) as error:
            print(f"Client error {addr}: {error}")
        finally:
            with clients_lock:
                registered = clients.pop(conn, None)
            if registered is not None:
                broadcast(f"{name} left the chat.", conn)
                print(f"{name} disconnected.")


def start_server() -> None:
    """Accept new connections while existing clients exchange messages."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
            server.bind((HOST, PORT))
            server.listen()
            print(f"Chat server listening on {HOST}:{PORT}")

            while True:
                conn, addr = server.accept()
                thread = threading.Thread(
                    target=handle_client, args=(conn, addr), daemon=True
                )
                thread.start()

    except KeyboardInterrupt:
        print("\nServer stopped.")
    except OSError as error:
        print(f"Server error: {error}")


if __name__ == "__main__":
    start_server()
