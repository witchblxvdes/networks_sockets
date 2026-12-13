import socket


def resolve_domain(domain: str) -> str | None:
    try:
        return socket.gethostbyname(domain)
    except socket.gaierror:
        return None


def main() -> None:
    while True:
        user_domain = input("Enter your domain: ")
        normalized_domain = user_domain.lower().strip()

        if normalized_domain == "":
            print("Input can`t be empty.")
            continue

        ip_address = resolve_domain(normalized_domain)

        if ip_address is None:
            print("Domain not found")
            continue

        print(f"IP Address: {ip_address}")
        break


if __name__ == "__main__":
    main()
