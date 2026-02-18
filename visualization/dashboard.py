import streamlit as st
import numpy as np
import pandas as pd
import time
from pylsl import resolve_byprop, StreamInlet
import matplotlib.pyplot as plt
import os
from datetime import datetime
from dsp.filters import butter_bandpass_filter, moving_average

# --- CONFIGURATION ---
WINDOW_SECONDS = 10
SAMPLING_RATE = 100
BUFFER_SIZE = WINDOW_SECONDS * SAMPLING_RATE

# --- SETUP SESSION STATE ---
if 'data_ecg' not in st.session_state:
    st.session_state.data_ecg = np.zeros(BUFFER_SIZE)
if 'data_resp' not in st.session_state:
    st.session_state.data_resp = np.zeros(BUFFER_SIZE)
if 'data_eeg' not in st.session_state:
    st.session_state.data_eeg = np.zeros((BUFFER_SIZE, 4)) # 4 Channels
if 'inlet_ecg' not in st.session_state:
    st.session_state.inlet_ecg = None
if 'inlet_resp' not in st.session_state:
    st.session_state.inlet_resp = None
if 'inlet_eeg' not in st.session_state:
    st.session_state.inlet_eeg = None
if 'is_running' not in st.session_state:
    st.session_state.is_running = False

def connect_lsl():
    """Attempts to connect to LSL streams."""
    if st.session_state.inlet_ecg is None:
        streams_ecg = resolve_byprop('type', 'ECG', timeout=1)
        if streams_ecg:
            st.session_state.inlet_ecg = StreamInlet(streams_ecg[0])
            st.toast("Connected to ECG Stream", icon="❤️")
        else:
            st.error("ECG Stream not found")

    if st.session_state.inlet_resp is None:
        streams_resp = resolve_byprop('type', 'Respiration', timeout=1)
        if streams_resp:
            st.session_state.inlet_resp = StreamInlet(streams_resp[0])
            st.toast("Connected to Respiration Stream", icon="🫁")
        else:
            st.error("Respiration Stream not found")

    if st.session_state.inlet_eeg is None:
        streams_eeg = resolve_byprop('type', 'EEG', timeout=1)
        if streams_eeg:
            st.session_state.inlet_eeg = StreamInlet(streams_eeg[0])
            st.toast("Connected to EEG Stream", icon="🧠")
        else:
            st.error("EEG Stream not found")

def disconnect_lsl():
    """Disconnects from LSL streams."""
    st.session_state.inlet_ecg = None
    st.session_state.inlet_resp = None
    st.session_state.inlet_eeg = None
    st.session_state.is_running = False
    st.toast("Disconnected from all streams", icon="🔌")

def update_buffers():
    """Pulls new samples and updates the buffers."""
    if st.session_state.inlet_ecg:
        samples, timestamps = st.session_state.inlet_ecg.pull_chunk()
        if samples:
            new_data = np.array(samples).flatten()
            st.session_state.data_ecg = np.roll(st.session_state.data_ecg, -len(new_data))
            st.session_state.data_ecg[-len(new_data):] = new_data
    
    if st.session_state.inlet_resp:
        samples, timestamps = st.session_state.inlet_resp.pull_chunk()
        if samples:
            new_data = np.array(samples).flatten()
            st.session_state.data_resp = np.roll(st.session_state.data_resp, -len(new_data))
            st.session_state.data_resp[-len(new_data):] = new_data

    if st.session_state.inlet_eeg:
        samples, timestamps = st.session_state.inlet_eeg.pull_chunk()
        if samples:
            new_data = np.array(samples) # Shape: (n_samples, 4)
            n_new = len(new_data)
            st.session_state.data_eeg = np.roll(st.session_state.data_eeg, -n_new, axis=0)
            st.session_state.data_eeg[-n_new:, :] = new_data

def save_snapshot():
    """Saves the current buffer and plot to disk."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    save_dir = "captured_data"
    os.makedirs(save_dir, exist_ok=True)
    
    # Save CSV
    data_dict = {
        'ECG': st.session_state.data_ecg,
        'Respiration': st.session_state.data_resp,
    }
    # Add EEG cols
    for i in range(4):
        data_dict[f'EEG_C{i+1}'] = st.session_state.data_eeg[:, i]
        
    df = pd.DataFrame(data_dict)
    csv_path = os.path.join(save_dir, f"biosignals_{timestamp}.csv")
    df.to_csv(csv_path, index=False)
    
    # Save Plot Image
    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
    
    ax1.plot(st.session_state.data_ecg, color='red')
    ax1.set_title("ECG")
    
    ax2.plot(st.session_state.data_resp, color='blue')
    ax2.set_title("Respiration")
    
    # EEG Plot (Multi-channel)
    ax3.plot(st.session_state.data_eeg)
    ax3.set_title("EEG (4 Channels)")
    ax3.legend([f'Ch{i+1}' for i in range(4)], loc='upper right', fontsize='small')
    
    plt.tight_layout()
    img_path = os.path.join(save_dir, f"plot_{timestamp}.png")
    plt.savefig(img_path)
    plt.close(fig)
    
    st.toast(f"Snapshot saved: {timestamp}", icon="📸")

# --- UI LAYOUT ---
st.set_page_config(page_title="MediSig Dashboard", layout="wide")
st.title("MediSig: Real-time Biosignal Visualizer")

# Sidebar for controls
with st.sidebar:
    st.header("Controls")
    if st.button("Connect Streams", use_container_width=True):
        connect_lsl()
    
    if st.button("Disconnect Streams", use_container_width=True):
        disconnect_lsl()

    st.divider()
    
    st.session_state.is_running = st.toggle("Start Streaming", value=st.session_state.is_running)
    
    if st.button("Capture Snapshot for ML", use_container_width=True):
        save_snapshot()

    st.divider()
    st.header("DSP Options")
    apply_filter = st.checkbox("Apply Real-time Filtering", value=True)

# Main display area
if st.session_state.inlet_ecg or st.session_state.inlet_resp or st.session_state.inlet_eeg:
    placeholder = st.empty()
    
    while st.session_state.is_running:
        update_buffers()
        
        with placeholder.container():
            col_a, col_b = st.columns(2)
            
            with col_a:
                st.subheader("Physiology (ECG + Resp)")
                
                ecg_to_plot = st.session_state.data_ecg
                resp_to_plot = st.session_state.data_resp
                
                if apply_filter:
                    # Apply simple bandpass to ECG (0.5 to 40 Hz)
                    try:
                        ecg_to_plot = butter_bandpass_filter(st.session_state.data_ecg, 0.5, 40, SAMPLING_RATE)
                        resp_to_plot = moving_average(st.session_state.data_resp, window_size=10)
                    except Exception as e:
                        st.warning(f"Filter error: {e}")

                chart_physio = pd.DataFrame({
                    "ECG": ecg_to_plot,
                    "Respiration": resp_to_plot
                })
                st.line_chart(chart_physio, height=300)
            
            with col_b:
                st.subheader("Brain Activity (EEG)")
                chart_eeg = pd.DataFrame(
                    st.session_state.data_eeg,
                    columns=['F-Left', 'F-Right', 'P-Left', 'P-Right']
                )
                st.line_chart(chart_eeg, height=300)
            
            # Control UI responsiveness
            time.sleep(0.05)
            
            # If user stopped the stream via toggle, we need to break the loop
            if not st.session_state.is_running:
                break
    
    if not st.session_state.is_running:
        st.info("Streaming paused. Use the sidebar to resume.")
else:
    st.info("Click 'Connect Streams' in the sidebar to start.")
