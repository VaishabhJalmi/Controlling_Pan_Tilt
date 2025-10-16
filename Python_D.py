// How to Use:

//Install pyserial: pip install pyserial
// Update serial_port to match your system (e.g., COM3 on Windows or /dev/ttyUSB0 on Linux).
//Run the script. It will stream Pelco-D packets every 0.1s for 60s. 

import numpy as np
import serial
import time

# Sinusoidal motion parameters
duration = 60  # seconds
interval = 0.1  # seconds
frequency = 0.1  # Hz
pan_amplitude = 30  # degrees
tilt_amplitude = 20  # degrees
pan_center = 180  # degrees
tilt_center = 45  # degrees

# Pelco-D address and serial port settings
camera_address = 1
serial_port = 'COM3'  # Change to your port
baud_rate = 9600

# Convert angle (0–360°) to Pelco-D position (0–65535)
def angle_to_position(angle):
    return int((angle / 360.0) * 65535)

# Build Pelco-D packet (7 bytes)
def build_pelco_d_packet(address, pan_pos, tilt_pos):
    command1 = 0x00
    command2 = 0x4B  # Example command for position
    data1 = (pan_pos >> 8) & 0xFF
    data2 = pan_pos & 0xFF
    data3 = (tilt_pos >> 8) & 0xFF
    data4 = tilt_pos & 0xFF
    checksum = (address + command1 + command2 + data1 + data2 + data3 + data4) % 256
    return bytes([0xFF, address, command1, command2, data1, data2, checksum])

# Open serial port
ser = serial.Serial(serial_port, baud_rate, timeout=1)

# Generate and send commands
timestamps = np.arange(0, duration, interval)
for t in timestamps:
    pan_angle = pan_center + pan_amplitude * np.sin(2 * np.pi * frequency * t)
    tilt_angle = tilt_center + tilt_amplitude * np.sin(2 * np.pi * frequency * t)
    pan_pos = angle_to_position(pan_angle)
    tilt_pos = angle_to_position(tilt_angle)
    packet = build_pelco_d_packet(camera_address, pan_pos, tilt_pos)
    ser.write(packet)
    time.sleep(interval)

ser.close()
print("Sinusoidal motion commands sent successfully over serial.")
