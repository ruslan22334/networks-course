import socket
import sys

if len(sys.argv) != 4:
    print("usage: python client.py <server_host> <server_port> <filename>")
    sys.exit(1)

host = sys.argv[1]
port = int(sys.argv[2])
filename = sys.argv[3]

if not filename.startswith('/'):
    filename = '/' + filename

try:
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect((host, port))
    
    request = f"GET {filename} HTTP/1.1\r\nHost: {host}\r\nConnection: close\r\n\r\n"
    client_socket.sendall(request.encode('utf-8'))
    
    response = b""
    while True:
        data = client_socket.recv(4096)
        if not data:
            break
        response += data
        
    print(response.decode('utf-8', errors='replace'))
    
except Exception as e:
    print(f"Error: {e}")
finally:
    client_socket.close()