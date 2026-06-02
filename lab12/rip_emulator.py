import threading
import queue
import time
import copy

NETWORK_CONFIG = {
    "198.71.243.61": ["42.162.54.248"],
    "42.162.54.248": ["198.71.243.61", "157.105.66.180"],
    "157.105.66.180": ["42.162.54.248", "122.136.243.149", "229.28.61.15"],
    "122.136.243.149": ["157.105.66.180"],
    "229.28.61.15": ["157.105.66.180"]
}

class Router(threading.Thread):
    def __init__(self, ip, neighbors, all_routers):
        super().__init__()
        self.ip = ip
        self.neighbors = neighbors
        self.all_routers = all_routers
        self.inbox = queue.Queue()    
        
        self.table = {self.ip: (self.ip, 0)}
        for neighbor_ip in neighbors:
            self.table[neighbor_ip] = (neighbor_ip, 1)
            
        self.lock = threading.Lock()
        self.running = True
        self.step = 0

    def print_table(self, title):
        with self.lock:
            print(f"\n{title}")
            print(f"{'[Source IP]':<17} {'[Destination IP]':<19} {'[Next Hop]':<17} {'[Metric]':<8}")
            for dest, (next_hop, metric) in sorted(self.table.items()):
                if dest == self.ip: continue 
                print(f"{self.ip:<17} {dest:<19} {next_hop:<17} {metric:>8}")

    def run(self):
        self.broadcast()
        
        while self.running:
            try:
                sender_ip, sender_table = self.inbox.get(timeout=0.5)
                self.process_update(sender_ip, sender_table)
            except queue.Empty:
                pass

    def process_update(self, sender_ip, sender_table):
        updated = False
        with self.lock:
            for dest, (next_hop, metric) in sender_table.items():
                new_metric = metric + 1 
                
                if dest not in self.table or new_metric < self.table[dest][1]:
                    self.table[dest] = (sender_ip, new_metric)
                    updated = True

        if updated:
            self.step += 1
            # вывод промежуточного шага пункта Б
            self.print_table(f"simulation step {self.step} of router {self.ip}")
            self.broadcast()

    def broadcast(self):
        with self.lock:
            table_copy = copy.deepcopy(self.table)
        
        for neighbor_ip in self.neighbors:
            if neighbor_ip in self.all_routers:
                self.all_routers[neighbor_ip].inbox.put((self.ip, table_copy))

def main():
    routers = {}
    
    for ip, neighbors in NETWORK_CONFIG.items():
        routers[ip] = Router(ip, neighbors, routers)
        
    # запуск потоков пункта В
    for r in routers.values():
        r.start()
        
    time.sleep(2)
    
    # сигнал остановки потоков
    for r in routers.values():
        r.running = False
    for r in routers.values():
        r.join()
        
    print("таблицы маршрутизации:")
    
    for ip, r in routers.items():
        r.print_table(f"final state of router {ip} table:")

if __name__ == "__main__":
    main()