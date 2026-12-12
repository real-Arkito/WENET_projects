import psutil
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from collections import deque
import time
interface = "Wi-Fi"

window_size = 60
interval = 1000  

download_data = deque([0] * window_size, maxlen=window_size)
upload_data = deque([0] * window_size, maxlen=window_size)
time_data = deque([0] * window_size, maxlen=window_size)
start_time = time.time()

previous = psutil.net_io_counters(pernic=True)[interface]

previous_time = time.time()
fig, ax = plt.subplots(figsize=(12, 6))

line_down, = ax.plot([], [], label="Download", color="blue")
line_up, = ax.plot([], [], label="Upload", color="red")

ax.set_title("Live Wi-Fi Network Monitoring")
ax.set_xlabel("Time (seconds)")
ax.set_ylabel("Speed (Mbps)")

ax.legend()
ax.grid(True)

ax.set_xlim(-window_size + 1, 0)
ax.set_ylim(bottom=0)
def update(frame):

    global previous, previous_time

    current = psutil.net_io_counters(pernic=True)[interface]
    current_time = time.time()

    elapsed = current_time - previous_time

    download = (current.bytes_recv - previous.bytes_recv) * 8 / elapsed / 1_000_000
    upload = (current.bytes_sent - previous.bytes_sent) * 8 / elapsed / 1_000_000

    previous = current
    previous_time = current_time

    download_data.append(download)
    upload_data.append(upload)

    time_data.append(current_time - start_time)

    line_down.set_data(time_data, download_data)
    line_up.set_data(time_data, upload_data)

    ax.set_xlim(0, max(window_size, current_time - start_time))

    ax.set_ylim(
        bottom=0,
        top=max(1, max(download_data) * 1.2, max(upload_data) * 1.2)
    )

    return line_down, line_up
ani = FuncAnimation(
    fig,
    update,
    interval=interval,
    blit=False,
    cache_frame_data=False
)

plt.tight_layout()
plt.show()