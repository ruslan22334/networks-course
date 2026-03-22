import socket
import sys
import os
import threading
import mimetypes
import urllib.parse

def handle_client(conn, addr, semaphore):
    try:
        request = conn.recv(1024).decode('utf-8')
        if not request:
            return
        
        first_line = request.split('\r\n')[0]
        filename = first_line.split()[1]

        filename = urllib.parse.unquote(filename)
        
        if filename == '/':
            filename = '/index.html'
            
        filepath = '.' + filename

        print('file ', filepath)
        
        if os.path.isfile(filepath):
            with open(filepath, 'rb') as f:
                content = f.read()
            
            content_type, _ = mimetypes.guess_type(filepath)
            
            if content_type is None:
                content_type = 'application/octet-stream'
                
            header = f"HTTP/1.1 200 OK\r\nContent-Type: {content_type}\r\n\r\n"
            
            response = header.encode('utf-8') + content
        else:
            error_html = b"<html><body><h1>404 Not Found</h1></body></html>"
            response = b"HTTP/1.1 404 Not Found\r\nContent-Type: text/html\r\n\r\n" + error_html
            
        conn.sendall(response)
    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()
        if semaphore:
            semaphore.release()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: python3 server.py <port> <concurrency>")
        sys.exit(1)
        
    port = int(sys.argv[1])
    
    semaphore = None
    if len(sys.argv) == 3:
        concurrency = int(sys.argv[2])
        semaphore = threading.BoundedSemaphore(concurrency)
        print(f"Сервер запущен с ограничением: {concurrency} потоков.")
        
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM) # ipv4 сокет по tcp 

    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind(('', port))
    server_socket.listen(5)
    
    print(f"сервер слушает порт {port}...")

    while True:
        conn, addr = server_socket.accept()
        
        if semaphore:
            semaphore.acquire() 
            
        thread = threading.Thread(target=handle_client, args=(conn, addr, semaphore))
        thread.start()