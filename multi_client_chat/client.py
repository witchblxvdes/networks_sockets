"""Send keyboard input and receive chat messages concurrently."""

import socket
import threading

HOST = "127.0.0.1"
PORT = 5002
MAX_LINE = 8192


def receive_messages(conn: socket.socket, stopped: threading.Event) -> None:
    """Display incoming lines while the user types."""
    try:
        with conn.makefile("r", encoding="utf-8") as stream:
            for line in stream:
                print(line.rstrip("\n"))
    except (OSError, UnicodeDecodeError) as error:
        if not stopped.is_set():
            print(f"Receive error: {error}")
    finally:
        if not stopped.is_set():
            stopped.set()
            print("Disconnected. Press Enter to exit.")


def start_client() -> None:
    """Join the chat and send messages until the user types /exit."""
    name = input("Nickname: ").strip()
    if not 1 <= len(name) <= 24:
        print("Use 1 to 24 characters.")
        return

    with socket.create_connection((HOST, PORT)) as conn:
        conn.sendall((name + "\n").encode("utf-8"))
        stopped = threading.Event()
        receiver = threading.Thread(target=receive_messages, args=(conn, stopped))
        receiver.start()

        try:
            print("Connected. Type /exit to leave.")
            while not stopped.is_set():
                message = input()
                if stopped.is_set() or message.strip().lower() == "/exit":
                    break

                data = (message + "\n").encode("utf-8")
                if len(data) > MAX_LINE:
                    print("Message too long. Use up to 8191 UTF-8 bytes.")
                    continue
                conn.sendall(data)
        finally:
            stopped.set()
            try:
                conn.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            receiver.join()


if __name__ == "__main__":
    try:
        start_client()
    except ConnectionRefusedError:
        print("Connection refused. Start the chat server first.")
    except OSError as error:
        print(f"Network error: {error}")
    except (KeyboardInterrupt, EOFError):
        print("\nClient stopped.")
