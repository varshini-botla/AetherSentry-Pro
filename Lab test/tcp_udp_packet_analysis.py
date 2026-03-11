from scapy.all import sniff, IP, TCP, UDP

def analyze_packet(packet):
    if packet.haslayer(IP):
        ip = packet[IP]

        if packet.haslayer(TCP):
            tcp = packet[TCP]
            print("TCP Packet")
            print("Source IP:", ip.src)
            print("Destination IP:", ip.dst)
            print("Source Port:", tcp.sport)
            print("Destination Port:", tcp.dport)
            print("-" * 40)

        elif packet.haslayer(UDP):
            udp = packet[UDP]
            print("UDP Packet")
            print("Source IP:", ip.src)
            print("Destination IP:", ip.dst)
            print("Source Port:", udp.sport)
            print("Destination Port:", udp.dport)
            print("-" * 40)

print("Starting TCP/UDP packet capture...")
sniff(filter="tcp or udp", prn=analyze_packet, count=10)
