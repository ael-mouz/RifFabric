import socket
import time

for port in (5004, 5006):
    with socket.create_connection(('127.0.0.1', port), timeout=5) as sock:
        sock.settimeout(2)
        sock.sendall(b'\r\necho P1_CONSOLE_OK\r\n')
        time.sleep(1)
        output = b''
        try:
            while True:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                output += chunk
        except TimeoutError:
            pass
        # Distinguish executed output from the terminal's command echo.
        assert b'\rP1_CONSOLE_OK\r\n' in output or b'\r\nP1_CONSOLE_OK\r\n' in output, repr(output)
        print(f'Console {port}: interactive command passed')
