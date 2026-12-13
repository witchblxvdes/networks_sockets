"""Send UTF-8 lines to a local TCP echo server and display its replies."""

import socket

HOST = "127.0.0.1"
PORT = 5000
BUFF_SIZE = 1024


def receive_response(client_socket: socket.socket) -> str | None:
    """Read one newline-terminated reply, even if it spans several reads.

    Args:
        client_socket: The connected socket with one outstanding request.

    Returns:
        The decoded reply without the newline, or None if the server
        disconnects before a complete reply arrives. An empty line is valid.

    Raises:
        OSError: If reading from the socket fails.
        UnicodeDecodeError: If the reply is not valid UTF-8.
    """
    buffer = b""

    while b"\n" not in buffer:
        data = client_socket.recv(BUFF_SIZE)
        if not data:
            return None
        buffer += data

    response = buffer.split(b"\n", 1)[0]
    return response.decode("utf-8")


def start_client() -> None:
    """Connect once and exchange one line at a time.

    Type exit to close the connection. Ignore case and surrounding spaces
    when checking the command, and preserve all other input exactly.
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
            client_socket.connect((HOST, PORT))
            print(f"Connected to {HOST}:{PORT}")

            while True:
                user_message = input("Enter your message: ")
                if user_message.lower().strip() == "exit":
                    break

                complete_message = user_message + "\n"
                encoded_message = complete_message.encode("utf-8")
                client_socket.sendall(encoded_message)

                response = receive_response(client_socket)
                if response is None:
                    print("Server disconnected before sending a complete reply.")
                    return

                print(f"Server response: {response}")

    except ConnectionRefusedError:
        print(f"Connection refused. Check that the server is running on {HOST}:{PORT}.")
    except ConnectionError as error:
        print(f"Connection lost: {error}")
    except OSError as error:
        print(f"Client I/O error: {error}")
    except UnicodeDecodeError:
        print("The reply contains invalid UTF-8.")
    except (KeyboardInterrupt, EOFError):
        print("\nClient stopped.")


if __name__ == "__main__":
    start_client()
