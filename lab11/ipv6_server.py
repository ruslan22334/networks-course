import socket

HOST = '::1'
PORT = 65432

with socket.socket(socket.AF_INET6, socket.SOCK_STREAM) as s:
    s.bind((HOST, PORT))
    s.listen()
    print("сервер запущен на порту", PORT)
    
    conn, addr = s.accept()
    with conn:
        print(f"подключен клиент: {addr}")
        while True:
            data = conn.recv(1024)
            if not data:
                break
            text = data.decode('utf-8').upper()
            conn.sendall(text.encode('utf-8'))