import socket
import struct
import time
import os

ICMP_ECHO_REQUEST = 8

def calculate_checksum(source_string):
    sum = 0
    count_to = (len(source_string) // 2) * 2
    for count in range(0, count_to, 2):
        this_val = source_string[count + 1] * 256 + source_string[count]
        sum = sum + this_val
        sum = sum & 0xffffffff
    if count_to < len(source_string):
        sum = sum + source_string[-1]
        sum = sum & 0xffffffff
    sum = (sum >> 16) + (sum & 0xffff)
    sum = sum + (sum >> 16)
    answer = ~sum
    answer = answer & 0xffff
    answer = answer >> 8 | (answer << 8 & 0xff00)
    return answer

def create_icmp_packet(packet_id):
    """Создает заголовок и полезную нагрузку ICMP пакета."""
    # для checksum нужны type, code, checksum, id, sequence
    header = struct.pack('bbHHh', ICMP_ECHO_REQUEST, 0, 0, packet_id, 1)
    data = struct.pack('d', time.time())
    calc_checksum = calculate_checksum(header + data)
    
    header = struct.pack('bbHHh', ICMP_ECHO_REQUEST, 0, socket.htons(calc_checksum), packet_id, 1)
    return header + data

def traceroute(dest_name, max_hops=30, attempts=3):
    try:
        dest_addr = socket.gethostbyname(dest_name)
    except socket.gaierror:
        print("неизвестный хост")
        return

    print(f"трассировка маршрута к {dest_name} [{dest_addr}], максимум {max_hops} прыжков\n")
    icmp = socket.getprotobyname('icmp')

    for ttl in range(1, max_hops + 1):
        print(f"{ttl:2d} ", end="")
        host_ip = None

        for attempt in range(attempts):
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_RAW, icmp)
            except PermissionError:
                print("\nтребуются права администратора")
                return

            sock.setsockopt(socket.SOL_IP, socket.IP_TTL, ttl)

            sock.settimeout(1.0)

            packet_id = os.getpid() & 0xFFFF
            packet = create_icmp_packet(packet_id)

            send_time = time.time()
            try:
                sock.sendto(packet, (dest_addr, 0))
                _, addr = sock.recvfrom(1024)
                recv_time = time.time()

                host_ip = addr[0]
                rtt = (recv_time - send_time) * 1000
                print(f"{rtt:5.1f} мс  ", end="")
            except socket.timeout:
                print("* ", end="")
            finally:
                sock.close()

        if host_ip:
            # пункт Б
            try:
                host_name = socket.gethostbyaddr(host_ip)[0]
                print(f" {host_name} [{host_ip}]")
            except socket.herror:
                print(f" {host_ip}")

            if host_ip == dest_addr:
                print("\nТрассировка завершена.")
                break
        else:
            print(" Превышен интервал ожидания для запроса.")

if __name__ == '__main__':
    dest_name = input("Введите домен для трассировки (по умолчанию google.com): ").strip()
    if not dest_name:
        dest_name = 'google.com'

    max_hops_input = input("Введите максимальное количество прыжков (по умолчанию 30): ").strip()
    max_hops = int(max_hops_input) if max_hops_input.isdigit() else 30

    attempts_input = input("Введите количество попыток для каждого прыжка (по умолчанию 3): ").strip()
    attempts = int(attempts_input) if attempts_input.isdigit() else 3

    traceroute(dest_name, max_hops=max_hops, attempts=attempts)