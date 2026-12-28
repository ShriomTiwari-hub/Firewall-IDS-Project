
from detection.ids_engine import detect_port_scan

# Simulate localhost connections across 12 ports
connections = []

for port in range(5000, 5012):
    connections.append({
        "Remote IP": "127.0.0.1",
        "Local Port": port
    })

result = detect_port_scan(connections)

print("Localhost detection result:", result)
