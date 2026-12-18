"""Query an ARK server using a minimal A2S_INFO probe."""
import socket

# Example address: replace with your ARK VM address.
target = ("192.0.2.163", 27015)
query = b"\xff\xff\xff\xffTSource Engine Query\x00"

try:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.settimeout(5)
        sock.connect(target)
        sock.send(query)
        reply = sock.recv(4096)
        if reply.startswith(b"\xff\xff\xff\xffA") and len(reply) >= 9:
            sock.send(query + reply[5:9])
            reply = sock.recv(4096)
except OSError as error:
    raise SystemExit(f"ARK query failed: {error}")

if not reply.startswith(b"\xff\xff\xff\xffI"):
    raise SystemExit(f"ARK returned an unexpected reply: {reply[:12].hex()}")
print("ARK query OK: received server info")
