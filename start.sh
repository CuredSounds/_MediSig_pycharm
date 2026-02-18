#!/bin/bash

# MediSig Startup Script
# This script launches both the biosignal simulation and the Streamlit dashboard.

# Function to handle cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Shutting down MediSig..."
    if [ ! -z "$SIM_PID" ]; then
        kill $SIM_PID 2>/dev/null
    fi
    exit
}

# Trap Ctrl+C (SIGINT) and kill signals
trap cleanup SIGINT SIGTERM EXIT

# Find python command
if command -v python3 >/dev/null 2>&1; then
    PYTHON_CMD=python3
elif command -v python >/dev/null 2>&1; then
    PYTHON_CMD=python
else
    echo "❌ Error: Python not found. Please install Python 3."
    exit 1
fi

echo "🚀 Starting MediSig System..."

# 1. Start the Bio-simulation in the background
echo "📡 [1/2] Initializing Biosignal Simulation..."
$PYTHON_CMD simulation/mock_biosignals.py &
SIM_PID=$!

# Give the simulation a second to start its LSL outlets
sleep 2

# 2. Launch the Streamlit Dashboard
echo "📊 [2/2] Launching Dashboard..."
$PYTHON_CMD -m streamlit run visualization/dashboard.py
