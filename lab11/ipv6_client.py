import socket

HOST = '::1'
PORT = 65432

with socket.socket(socket.AF_INET6, socket.SOCK_STREAM) as s:
    s.connect((HOST, PORT))
    message = "meooow (мяу)"
    s.sendall(message.encode('utf-8'))
    
    data = s.recv(1024)
    print(f"получен ответ: {data.decode('utf-8')}")