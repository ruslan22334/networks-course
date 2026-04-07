import matplotlib.pyplot as plt

F = 15000  
us = 30    
d = 2      
N_values = [10, 100, 1000]
u_values = [0.3, 0.7, 2.0] 

def calc_cs(N):
    return max(N * F / us, F / d)

def calc_p2p(N, u):
    return max(F / us, F / d, N * F / (us + N * u))

time_cs = [calc_cs(N) for N in N_values]
time_p2p_u1 = [calc_p2p(N, u_values[0]) for N in N_values]
time_p2p_u2 = [calc_p2p(N, u_values[1]) for N in N_values]
time_p2p_u3 = [calc_p2p(N, u_values[2]) for N in N_values]

plt.figure(figsize=(10, 6))

plt.plot(N_values, time_cs, label='Client-Server', marker='o', linestyle='-', linewidth=2.5, color='red')
plt.plot(N_values, time_p2p_u1, label=f'P2P (u = {u_values[0]} Мбит/с)', marker='s', linestyle='--', linewidth=2)
plt.plot(N_values, time_p2p_u2, label=f'P2P (u = {u_values[1]} Мбит/с)', marker='^', linestyle='--', linewidth=2)
plt.plot(N_values, time_p2p_u3, label=f'P2P (u = {u_values[2]} Мбит/с)', marker='d', linestyle='--', linewidth=2)

plt.xscale('log')
plt.yscale('log')
plt.xticks(N_values, N_values)

plt.xlabel('Количество пиров (N)')
plt.ylabel('Минимальное время раздачи, сек (log)')
plt.grid(True, which="both", ls="--", alpha=0.5)
plt.legend()

plt.savefig('task2.png', dpi=300, bbox_inches='tight')
