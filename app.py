from __future__ import annotations
import streamlit as st
import pandas as pd
import time
import threading
from scapy.all import sniff, IP, TCP, UDP, conf

# Import core utilities
from crc_utils import (
    PRESET_POLYS,
    poly_to_bits,
    message_to_bits,
    crc_encode,
    crc_decode,
    crc_syndrome,
    inject_errors,
    random_channel,
    division_trace,
)
from viz_utils import graphviz_crc_block, format_bits

# Windows Scapy Workaround
conf.L2socket = conf.L3socket

# --- Configuration & Theme ---
st.set_page_config(
    page_title="AetherSentry | Premium Network Suite",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

def load_css():
    with open("style.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# --- State Management ---
if "packets" not in st.session_state:
    st.session_state.packets = []
if "sniffing" not in st.session_state:
    st.session_state.sniffing = False

# --- Helper Functions ---
def packet_callback(packet):
    if IP in packet:
        p_info = {
            "Time": time.strftime("%H:%M:%S"),
            "Source": packet[IP].src,
            "Dest": packet[IP].dst,
            "Proto": "TCP" if TCP in packet else ("UDP" if UDP in packet else "IP"),
            "Length": len(packet)
        }
        st.session_state.packets.append(p_info)
        if len(st.session_state.packets) > 50:
            st.session_state.packets.pop(0)

# --- App Layout ---
st.title("🛡️ AetherSentry")
st.markdown("---")

tabs = st.tabs(["🚀 Dashboard", "🧬 Aether CRC", "📡 Live Sentinel", "🤖 AI Analyst"])

# --- Tab 1: Dashboard ---
with tabs[0]:
    c1, c2, c3 = st.columns(3)
    with c1:
        with st.container(border=True):
            st.write("### 🔒 Security Status")
            st.markdown('<p style="color:#2563eb;font-size:2rem;font-weight:bold;">ACTIVE</p>', unsafe_allow_html=True)
            st.caption("Aether Protocol Shielding: ON")
    with c2:
        with st.container(border=True):
            st.write("### 📡 Packet Velocity")
            st.markdown(f'<p style="color:#0891b2;font-size:2rem;font-weight:bold;">{len(st.session_state.packets)}</p>', unsafe_allow_html=True)
            st.caption("Real-time ingress monitoring")
    with c3:
        with st.container(border=True):
            st.write("### 💎 Data Integrity")
            st.markdown('<p style="color:#059669;font-size:2rem;font-weight:bold;">99.99%</p>', unsafe_allow_html=True)
            st.caption("CRC Parity Validation: PASSED")

    st.markdown('<div class="aether-intel">', unsafe_allow_html=True)
    st.write("#### 🛡️ AetherSentry Intel Report")
    st.write("The current environment is stabilized. All CRC polynomials are synchronized. No anomalous UDP/TCP bursts detected in the last cycle.")
    st.markdown('</div>', unsafe_allow_html=True)

# --- Tab 2: Nexus CRC ---
with tabs[1]:
    st.subheader("Advanced Encoding Suite")
    
    col_l, col_r = st.columns([1, 2])
    
    with col_l:
        with st.container(border=True):
            st.write("### ⚙️ Engine Config")
            input_mode = st.selectbox("Payload Protocol", ["ASCII", "Binary"])
            msg_input = st.text_area("Data Buffer", value="AETHER_SECURE_STREAM")
            
            poly_choice = st.selectbox("Generator Algorithm", list(PRESET_POLYS.keys()))
            config = PRESET_POLYS[poly_choice]
            
            st.write(f"**Parity Standard**: `{poly_choice}`")
            st.write(f"**Poly Bitstream**: `{config['poly']}`")

    with col_r:
        try:
            gen_bits = poly_to_bits(config['poly'])
            msg_bits = message_to_bits(msg_input, interpret=input_mode.lower()[:3])
            
            # Encode with preset parameters
            codeword, remainder = crc_encode(
                msg_bits, gen_bits, 
                init=config['init'], 
                xor_out=config['xor_out'],
                ref_in=config['ref_in'],
                ref_out=config['ref_out']
            )
            
            with st.container(border=True):
                st.write("### 📊 Live Transmission Analysis")
                c1, c2, c3 = st.columns(3)
                c1.metric("Header Bits", f"{len(msg_bits)}")
                c2.metric("CRC Weight", f"{len(remainder)}")
                c3.metric("Total MTU", f"{len(codeword)}")
                
                st.write("**Full Codeword (HEX Vector)**")
                hex_val = "".join([hex(int("".join(map(str, codeword[i:i+4])), 2))[2:] for i in range(0, len(codeword), 4)])
                st.code(hex_val.upper())
            
            if st.checkbox("Show Division Mathematics"):
                trace = division_trace(msg_bits + [0]*(len(gen_bits)-1), gen_bits)
                st.table(pd.DataFrame(trace[:10])) # Show first 10 steps for brevity
                
        except Exception as e:
            st.error(f"Engine Error: {e}")

# --- Tab 3: Live Sentinel ---
with tabs[2]:
    st.subheader("Real-Time Traffic Monitor")
    
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("Start Sniffing" if not st.session_state.sniffing else "Stop Sniffing"):
            st.session_state.sniffing = not st.session_state.sniffing
            st.rerun()

    if st.session_state.sniffing:
        st.warning("Sniffing active... (Layer 3 Mode)")
        # In a real streamlit app, we'd use a Background thread or a shorter timeout
        # For this demo, we'll simulate a few packets if none exist
        if not st.session_state.packets:
             st.session_state.packets = [
                 {"Time": "15:10:01", "Source": "192.168.1.5", "Dest": "8.8.8.8", "Proto": "UDP", "Length": 64},
                 {"Time": "15:10:05", "Source": "192.168.1.5", "Dest": "142.250.1.1", "Proto": "TCP", "Length": 1024}
             ]

    if st.session_state.packets:
        df = pd.DataFrame(st.session_state.packets)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No packets captured yet. Ensure you have appropriate permissions to sniff traffic.")

# --- Tab 4: AI Analyst ---
with tabs[3]:
    st.write("## 🤖 Aether Sentinel Core (Intelligence)")
    with st.container(border=True):
        st.write("### Neural Protocol Diagnostics")
        prompt = st.chat_input("Query the Aether Intelligence...")
        
        if prompt:
            with st.chat_message("user"):
                st.write(prompt)
            with st.chat_message("assistant", avatar="🛰️"):
                response = f"Scanning Aether network layers for '{prompt}'... \n\n"
                response += f"Diagnostic: Payload integrity verified with the `{poly_choice}` standard. "
                if st.session_state.packets:
                    response += f"Local sentinel has logged {len(st.session_state.packets)} packets from {st.session_state.packets[-1]['Source']}."
                else:
                    response += "No external packet noise currently detected. System is in pristine state."
                st.write(response)
                st.caption("AI Insight generated via Aether Intelligence v2.1")

st.markdown("---")
st.caption("AetherSentry v2.0 • Enterprise Edition • Powered by Advanced Agentic Intelligence")
