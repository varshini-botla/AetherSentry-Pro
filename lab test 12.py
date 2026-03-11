from scapy.all import sniff, IP, TCP, UDP, conf

# Use Layer 3 socket (NO WinPcap needed)
conf.L3socket

def analyze_packet(packet):
    if IP in packet:
        print("IP Packet")
        print("Source IP:", packet[IP].src)
        print("Destination IP:", packet[IP].dst)

        if TCP in packet:
            print("Protocol: TCP")
            print("Source Port:", packet[TCP].sport)
            print("Destination Port:", packet[TCP].dport)

        elif UDP in packet:
            print("Protocol: UDP")
            print("Source Port:", packet[UDP].sport)
            print("Destination Port:", packet[UDP].dport)

        print("-" * 40)

print("Starting TCP/UDP packet capture (Layer 3)...")
sniff(prn=analyze_packet, count=10, store=False)
