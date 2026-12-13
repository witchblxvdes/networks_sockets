# Network Programming in Python

Six exercises explore how devices find each other and exchange data. Start with a network diagram, resolve a hostname, build TCP and UDP services, then use a diagnostic tool to check one of the services you started.

**Python 3.10+** · **Standard library only** · **Local examples on `127.0.0.1`**

| Exercise | What you will do | Entry point or deliverable | Terminals |
| --- | --- | --- | --- |
| [1. Network fundamentals](#1-network-fundamentals) | Map a home or classroom network | [Diagram](network_fundamentals/network_diagram.png) · [draw.io source](network_fundamentals/network_diagram.drawio) | — |
| [2. DNS resolver](#2-dns-resolver) | Find one IPv4 address for a hostname | [main.py](dns_resolver/main.py) | 1 |
| [3. TCP echo server](#3-tcp-echo-server) | Send several messages over one connection | [server.py](tcp_echo_server/server.py) · [client.py](tcp_echo_server/client.py) | 2 |
| [4. UDP time server](#4-udp-time-server) | Ask for the server’s local time | [server.py](udp_time_server/server.py) · [client.py](udp_time_server/client.py) | 2 |
| [5. Multi-client chat](#5-multi-client-chat) | Exchange messages between concurrent clients | [server.py](multi_client_chat/server.py) · [client.py](multi_client_chat/client.py) | 3 or more |
| [6. Network diagnostic tool](#6-network-diagnostic-tool) | Resolve a host and test one TCP port | [main.py](network_diagnostic_tool/main.py) | 1 plus the target service |

## Getting started

Open the project folder in VS Code. In **Terminal → New Terminal**, check your Python version.

```sh
python --version
```

All commands below run from the **repository root**, the folder containing this README. On Windows, you can replace `python` with `py` if needed. No package installation is required.

For a quick check, run `python dns_resolver/main.py` and enter `localhost`. A typical result is `127.0.0.1`. The local examples work on one computer without an internet connection. Public domain names may require access to a DNS resolver.

### Local services

| Service | Transport | Server address | How to finish |
| --- | --- | --- | --- |
| Echo | TCP | `127.0.0.1:5000` | Type `exit` in the client. |
| Time | UDP | `127.0.0.1:8000` | The client exits after one request. |
| Chat | TCP | `127.0.0.1:5002` | Type `/exit` in each client. |

Start the server first and leave its terminal open. Run each client in a separate terminal. Press **Ctrl+C** in the server terminal to stop it. To change a port, update `PORT` in both scripts for that exercise.

## 1. Network fundamentals

The diagram shows a sample home network. Follow the solid Ethernet lines from the router through the switch to the desktop, printer and wireless access point. The dashed lines connect the laptop, smartphone and smart TV over Wi-Fi.

![Home network with one router, an Ethernet switch, an access point and five clients](network_fundamentals/network_diagram.png)

[Open the full-size diagram](network_fundamentals/network_diagram.png) · [Download the editable draw.io diagram](network_fundamentals/network_diagram.drawio)

### Address plan

| Device or service | IPv4 address or range | Role |
| --- | --- | --- |
| Router WAN interface | `203.0.113.10` | Example public address reserved for documentation. |
| Router LAN interface | `192.168.1.1` | Default gateway and DNS forwarder on the local network. |
| Unmanaged switch | No management address | Connects wired devices in the same LAN. |
| Access point | `192.168.1.2` | Static management address. Bridges wireless clients to Ethernet. |
| Printer | `192.168.1.20` | Static address outside the DHCP pool. |
| DHCP server on the router | `192.168.1.100` through `192.168.1.199` | Assigns client addresses, subnet mask, gateway and DNS settings. |
| Desktop PC and laptop | `192.168.1.100` and `192.168.1.101` | Example DHCP leases. |
| Smartphone and smart TV | `192.168.1.102` and `192.168.1.103` | Example DHCP leases. |

The LAN uses `192.168.1.0/24` with subnet mask `255.255.255.0`. The two roles of DHCP and DNS are easiest to see when the laptop joins Wi-Fi. DHCP supplies the network settings. When the laptop looks up a domain, it asks the router at `192.168.1.1`, which can forward the query to an upstream resolver.

A local print job travels from the laptop through the access point and switch to the printer. The router is the gateway for traffic outside this subnet. The Python examples below run on `127.0.0.1`, which always refers to the current computer.

## 2. DNS resolver

The resolver accepts a domain name and prints one IPv4 address. Enter a hostname such as `example.com` without `https://` or a path.

```sh
python dns_resolver/main.py
```

**Example session**

```text
Enter your domain:   LOCALHOST
IP Address: 127.0.0.1
```

`main()` trims surrounding whitespace, converts the name to lowercase and rejects empty input. `resolve_domain()` calls `socket.gethostbyname()` through the operating system’s resolver. The system can use a local hosts file or cached information as well as DNS.

If lookup raises `socket.gaierror`, the function returns `None`. The program prints `Domain not found` and asks again. A temporary resolver failure can produce the same message. After one successful lookup the program exits.

**Try it.** Submit an empty line, then enter `localhost`. The first input should trigger another prompt. To see multiple addresses for a host, use [Exercise 6](#6-network-diagnostic-tool).

## 3. TCP echo server

The client sends a line and waits for the server to send it back. You can repeat this over the same TCP connection. The server handles one active client at a time.

**Terminal 1 — server**

```sh
python tcp_echo_server/server.py
```

Wait for `Server listening on 127.0.0.1:5000`.

**Terminal 2 — client**

```sh
python tcp_echo_server/client.py
```

```text
Connected to 127.0.0.1:5000
Enter your message: Hello, TCP!
Server response: Hello, TCP!
Enter your message: Привіт
Server response: Привіт
Enter your message: exit
```

The client checks `exit` locally, ignoring case and surrounding spaces. It preserves the original capitalization and spaces in other messages. An empty line is valid.

### How the receiver finds message boundaries

TCP delivers an ordered stream of bytes. One read may contain part of a line, an entire line or several lines. The client encodes text as UTF-8 and appends a newline delimiter. Both programs use `BUFF_SIZE = 1024` as the maximum number of bytes to read **per call**. Longer messages can span several calls.

The server’s `handle_client()` keeps a separate byte buffer for the active connection. The table traces one possible sequence of reads.

| Bytes returned by `recv()` | Complete lines echoed | Bytes left in the buffer |
| --- | --- | --- |
| `b"Hel"` | None | `b"Hel"` |
| `b"lo\nWor"` | `b"Hello\n"` | `b"Wor"` |
| `b"ld\nHi\n"` | `b"World\n"` and `b"Hi\n"` | `b""` |

The server splits at the first newline repeatedly, sends each complete line and retains the unfinished tail. On the client, `receive_response()` waits for a complete line before decoding it. This also handles a UTF-8 character split across reads.

An empty message arrives as `b"\n"`. A TCP read returning `b""` means the peer has finished sending. If the connection ends halfway through a message, the server discards the incomplete line. The client reports an incomplete reply and exits.

**Try it.** Send a line longer than 1024 bytes. You should receive one complete reply. Then type `exit` and start the client again. The server should accept the new connection.

## 4. UDP time server

The client sends one UDP datagram containing `TIME`. The server replies with its current local time in 24-hour format, including seconds. It computes the time when it processes each request.

**Terminal 1 — server**

```sh
python udp_time_server/server.py
```

**Terminal 2 — client**

```sh
python udp_time_server/client.py
```

**Example client output**

```text
Current time: 08:17:28
```

The server uses `recvfrom()` to receive the request and its sender’s address. It passes that address to `sendto()` so the reply goes back to the requesting client. UDP preserves datagram boundaries, so this protocol needs no newline delimiter. Both programs use a 1024-byte receive buffer for these short messages.

| Request bytes | Server reply |
| --- | --- |
| `b"TIME"` | Current local time, for example `08:17:28` |
| `b"  tImE  "` | Current local time |
| `b"DATE"` | `Unknown command` |
| `b"\xff"` | `Invalid message encoding` |

The supplied client always sends `b"TIME"`. To try another command while the server is running, open a Python session in a second terminal and run this snippet.

```python
import socket

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
    client.settimeout(5)
    client.sendto(b"DATE", ("127.0.0.1", 8000))
    reply, address = client.recvfrom(1024)
    print(reply.decode("utf-8"))
```

**Expected reply** — `Unknown command`.

**Try it.** Stop the server and run the supplied client again. If no reply arrives within five seconds, it prints `Server response timed out.` Some operating systems report a network error sooner. The client makes one attempt and exits.

## 5. Multi-client chat

The chat server accepts several TCP connections at once. Each user has a nickname and can receive messages while typing.

**Terminal 1 — server**

```sh
python multi_client_chat/server.py
```

**Terminals 2 and 3 — run this command once in each terminal**

```sh
python multi_client_chat/client.py
```

Choose `Alex` in Terminal 2 and `Sam` in Terminal 3. Once both clients have connected, try the following sequence.

| Action | What Alex sees from the server | What Sam sees from the server |
| --- | --- | --- |
| Sam joins after Alex | `Sam joined the chat.` | — |
| Alex types `Hello!` | — | `Alex: Hello!` |
| Sam types `Hi, Alex!` | `Sam: Hi, Alex!` | — |
| Sam types `/exit` | `Sam left the chat.` | Client exits |

The sender sees their own typed input in the terminal. The server sends each message to the **other** connected clients. Blank messages are ignored.

### Protocol and limits

- The first UTF-8 line contains a nickname of 1–24 characters after trimming spaces. Choose different names so readers can tell users apart. The server allows duplicate names.
- Each following line contains a chat message. The client allows up to 8191 UTF-8 bytes of text plus the newline. A character can occupy several bytes.
- The client handles `/exit` locally. On disconnect, the server removes the client and announces the departure.
- The chat runs on the local machine. It has no authentication, encryption or persistent message history.

### How the threads cooperate

| Component | Responsibility |
| --- | --- |
| `start_server()` | Accepts new connections and starts one worker thread for each client. |
| `handle_client()` | Reads the nickname and subsequent messages with `makefile()` and `readline()`. Cleans up the connection in `finally`. |
| `broadcast()` | Takes a snapshot of the client registry and forwards a line to the other clients. |
| `clients_lock` | Protects the registry while threads add, remove or copy client entries. |
| Per-client send lock | Keeps concurrent writers from mixing bytes in messages to the same recipient. |
| `receive_messages()` | Displays incoming messages on a background thread while the main client thread waits for keyboard input. |
| `threading.Event` | Signals that the client should stop. The main thread shuts down the socket and waits for the receiver with `join()`. |

**Try it.** Add a third client. Disconnect one of the original clients and send another message. The two remaining clients should still be able to exchange messages. If the server stops while a client waits for keyboard input, press Enter to finish.

## 6. Network diagnostic tool

This tool answers two questions. Which IP addresses does the system resolver return for a host? Can the program establish a TCP connection to the requested port on any of them?

Start the [chat server](#5-multi-client-chat) in one terminal. In another terminal, run the diagnostic program.

```sh
python network_diagnostic_tool/main.py
```

**Example with the chat server running**

```text
Domain or IP address: 127.0.0.1
TCP port: 5002
IP address: 127.0.0.1
TCP connection succeeded on 127.0.0.1, port 5002.
```

**Example after stopping the server and running the check again**

```text
Domain or IP address: 127.0.0.1
TCP port: 5002
IP address: 127.0.0.1
127.0.0.1: connection refused.
Could not establish a TCP connection.
```

### How to interpret the result

1. `main()` requires a nonempty hostname or IP address and an integer port from 1 to 65535.
2. `check_service()` calls `socket.getaddrinfo()` for TCP, removes duplicate endpoints and prints the available IPv4 and IPv6 addresses.
3. It tries the addresses in order and stops at the first successful connection. Each connection attempt has a five-second timeout. Name resolution can take additional time.
4. The socket closes immediately after the check. Success confirms that a service accepted a TCP connection. It does not verify the service’s application protocol or the content of its replies.

**Try it.** With the chat running, enter `localhost` and `5002`. On systems that resolve `localhost` to both `::1` and `127.0.0.1`, the IPv6 attempt may fail before the IPv4 attempt succeeds. The chat server listens on IPv4.

Use TCP port `5000` for the echo server or `5002` for the chat. The time server uses UDP, so a TCP check on port `8000` cannot establish whether the time server is working.

## Troubleshooting

| Symptom | Likely explanation and next step |
| --- | --- |
| Python cannot open the script | Check that the terminal is in the project root and that the folder name matches the command. |
| The server prints a startup message and waits | It is ready. Open a second terminal and run the matching client. |
| Address already in use | Stop the other server instance or change the port in both scripts. |
| Connection refused | Check that the TCP server is running on the target address and port. |
| The second echo client waits | The first client still owns the active session. Type `exit` there or try the multi-client chat. |
| UDP request times out | Check that both scripts use UDP port `8000`. Restart the time server and run the client again. |
| Hostname lookup fails | Try `localhost` first. For external hosts, check the spelling, network connection and DNS settings. |
| A chat message appears on the line being typed | The receiver thread and keyboard input share the same terminal. Press Enter to submit the current message. |
