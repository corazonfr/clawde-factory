# Run Python inside the open Blender (blender-mcp add-on socket on localhost:9876).
# usage: python bl.py script.py        (prints the add-on's JSON reply)
#        python bl.py -c "print(1)"
import json, socket, sys

def run(code, timeout=1800):
    s = socket.create_connection(("127.0.0.1", 9876), timeout=10)
    s.sendall(json.dumps({"type": "execute_code", "params": {"code": code}}).encode())
    s.settimeout(timeout)
    buf = b""
    while True:
        chunk = s.recv(65536)
        if not chunk:
            break
        buf += chunk
        try:
            return json.loads(buf.decode())
        except ValueError:
            continue
    return json.loads(buf.decode())

if __name__ == "__main__":
    code = sys.argv[2] if sys.argv[1] == "-c" else open(sys.argv[1], encoding="utf-8").read()
    r = run(code)
    out = json.dumps(r, indent=1)
    print(out[:6000])
