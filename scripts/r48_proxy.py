# -*- utf-8 -*-
"""本地 CONNECT 代理（仅白名单）：把 github.com 隧道指向可用 IP，保留客户端 SNI/证书校验。
监听 127.0.0.1:18080；只在 github.com:443 与 api.github.com:443 做 IP 映射，其他主机直连。
"""
import socket, threading, sys, time

LISTEN = ('127.0.0.1', 18080)
MAP = {
    'github.com': ('140.82.112.3', 443),
    'api.github.com': ('20.205.243.168', 443),
}
ALLOW = set(MAP)


def pump(src, dst):
    try:
        while True:
            data = src.recv(65536)
            if not data:
                break
            dst.sendall(data)
    except Exception:
        pass
    finally:
        for s in (src, dst):
            try:
                s.close()
            except Exception:
                pass


def handle(c):
    try:
        head = c.recv(8192).decode('latin1')
        if not head:
            c.close(); return
        line = head.split('\r\n')[0]
        parts = line.split()
        if len(parts) < 2 or parts[0].upper() != 'CONNECT':
            c.sendall(b'HTTP/1.1 405 Method Not Allowed\r\n\r\n'); c.close(); return
        host, port = parts[1].rsplit(':', 1)
        port = int(port)
        if host not in ALLOW:
            c.sendall(b'HTTP/1.1 403 Forbidden\r\n\r\n'); c.close(); return
        dst_ip, dst_port = MAP.get(host, (host, port))
        up = socket.create_connection((dst_ip, dst_port), timeout=20)
        c.sendall(b'HTTP/1.1 200 Connection Established\r\n\r\n')
        threading.Thread(target=pump, args=(c, up), daemon=True).start()
        pump(up, c)
    except Exception:
        try: c.close()
        except Exception: pass


def main():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(LISTEN)
    srv.listen(64)
    print('proxy listening on %s:%d' % LISTEN, flush=True)
    while True:
        c, _ = srv.accept()
        threading.Thread(target=handle, args=(c,), daemon=True).start()


if __name__ == '__main__':
    main()
