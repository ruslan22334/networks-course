import socket
import os
import sys
import struct
import time
import select

ICMP_ECHO_REQUEST = 8
ICMP_ECHO_REPLY = 0
ICMP_DEST_UNREACHABLE = 3

def calculate_checksum(source_string):
    """
    Контрольная сумму по RFC1071
    """
    sum = 0
    count_to = (len(source_string) // 2) * 2
    count = 0
    while count < count_to:
        this_val = source_string[count + 1] * 256 + source_string[count]
        sum = sum + this_val
        sum = sum & 0xffffffff
        count = count + 2
    
    if count_to < len(source_string):
        sum = sum + source_string[len(source_string) - 1]
        sum = sum & 0xffffffff
        
    sum = (sum >> 16) + (sum & 0xffff)
    sum = sum + (sum >> 16)
    answer = ~sum
    answer = answer & 0xffff
    answer = answer >> 8 | (answer << 8 & 0xff00)
    return answer

class Pinger:
    def __init__(self, target_host):
        self.target_host = target_host
        try:
            self.dest_ip = socket.gethostbyname(target_host)
        except socket.gaierror:
            print(f"Не удалось пропинговать хост: {target_host}")
            sys.exit()
            
        self.my_id = os.getpid() & 0xFFFF
        self.seq_number = 1
        
        self.sent_packets = 0
        self.received_packets = 0
        self.rtt_list = []

    def create_packet(self):
        header = struct.pack("bbHHh", ICMP_ECHO_REQUEST, 0, 0, self.my_id, self.seq_number)
        
        data = struct.pack("d", time.time())
        
        my_checksum = calculate_checksum(header + data)
        
        header = struct.pack("bbHHh", ICMP_ECHO_REQUEST, 0, socket.htons(my_checksum), self.my_id, self.seq_number)
        return header + data

    def send_ping(self):
        try:
            my_socket = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.getprotobyname("icmp"))
        except PermissionError:
            print("Ошибка: Для работы с RAW сокетами нужны права Администратора или sudo!")
            sys.exit()

        packet = self.create_packet()
        my_socket.sendto(packet, (self.dest_ip, 1))
        self.sent_packets += 1
        
        ready = select.select([my_socket], [], [], 1.0)
        
        if ready[0] == []: 
            print(f"Ответ от {self.dest_ip}: Превышен интервал ожидания для запроса.")
        else:
            time_received = time.time()
            rec_packet, addr = my_socket.recvfrom(1024)
            
            ip_header_length = (rec_packet[0] & 0x0F) * 4
            icmp_header = rec_packet[ip_header_length:ip_header_length + 8]
            
            icmp_type, code, checksum, packet_id, sequence = struct.unpack("bbHHh", icmp_header)
            
            if icmp_type == ICMP_ECHO_REPLY and packet_id == self.my_id:
                time_sent_packet = struct.unpack("d", rec_packet[ip_header_length + 8:ip_header_length + 16])[0]
                rtt = (time_received - time_sent_packet) * 1000
                self.received_packets += 1
                self.rtt_list.append(rtt)
                print(f"Ответ от {addr[0]}: число байт={len(rec_packet[ip_header_length:])} время={rtt:.2f}мс seq={sequence}")
            
            elif icmp_type == ICMP_DEST_UNREACHABLE: 
                errors = {
                    0: "Сеть назначения недоступна",
                    1: "Хост назначения недоступен",
                    2: "Протокол недоступен",
                    3: "Порт недоступен"
                }
                err_msg = errors.get(code, f"Неизвестная ошибка (Код {code})")
                print(f"Ответ от {addr[0]}: Ошибка - {err_msg}")
            else:
                print(f"Получен другой ICMP пакет: Тип {icmp_type}, Код {code}")
                
        my_socket.close()
        self.seq_number += 1

    def print_stats(self):
        print(f"\nСтатистика Ping для {self.dest_ip}:")
        loss = ((self.sent_packets - self.received_packets) / self.sent_packets) * 100 if self.sent_packets > 0 else 0
        print(f"    Пакетов: отправлено = {self.sent_packets}, получено = {self.received_packets}, потеряно = {int(loss)}%")
        
        if self.rtt_list:
            print("Приблизительное время приема-передачи в мс:")
            avg = sum(self.rtt_list) / len(self.rtt_list)
            print(f"    Минимальное = {min(self.rtt_list):.2f}мс, Максимальное = {max(self.rtt_list):.2f}мс, Среднее = {avg:.2f}мс")

if __name__ == '__main__':
    target = input("Хост для пингования (например google.com): ")
    pinger = Pinger(target)
    
    print(f"\nОбмен пакетами с {target} [{pinger.dest_ip}]:")
    try:
        for i in range(4): 
            pinger.send_ping()
            time.sleep(1)
    except KeyboardInterrupt:
        pass # Завершение по Ctrl+C
    finally:
        pinger.print_stats()