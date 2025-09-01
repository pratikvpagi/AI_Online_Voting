from scapy.all import sniff, TCP, IP
from collections import defaultdict
import time
import os

# Track IP traffic count
ip_count = defaultdict(int)
start_time = time.time()

# Configuration
TIME_WINDOW = 10   # seconds
THRESHOLD = 20     # max packets allowed per IP per time window
LOG_FILE = "nids_alerts.log"

def log_alert(message):
    with open(LOG_FILE, "a") as f:
        f.write(f"{time.ctime()} - {message}\n")

def detect_attack(packet):
    global start_time

    if packet.haslayer(IP) and packet.haslayer(TCP):
        src_ip = packet[IP].src
        dst_ip = packet[IP].dst
        sport = packet[TCP].sport
        dport = packet[TCP].dport

        ip_count[src_ip] += 1

        print(f"[+] Packet: {src_ip}:{sport} -> {dst_ip}:{dport}")

        # Check if time window passed
        if time.time() - start_time > TIME_WINDOW:
            for ip, count in ip_count.items():
                if count > THRESHOLD:
                    alert = f"[ALERT] ⚠️ Possible DoS from {ip} - {count} packets in {TIME_WINDOW} sec"
                    print(alert)
                    log_alert(alert)
                    try:
                        # Windows beep
                        if os.name == "nt":
                            import winsound
                            winsound.Beep(1000, 500)
                    except:
                        pass
            ip_count.clear()
            start_time = time.time()

def start_sniffing():
    print("[*] Network IDS running... Watching TCP port 5000...\n")
    sniff(filter="tcp port 5000", prn=detect_attack, store=0)

if __name__ == "__main__":
    start_sniffing()
