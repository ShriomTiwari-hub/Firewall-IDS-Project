
from detection.ids_engine import detect_port_scan


# Simulated network connections
test_connections = []

# Simulate one remote IP contacting 12 different local ports
for port in range(20, 32):

    test_connections.append({
        "Remote IP": "192.168.1.50",
        "Local Port": port
    })


# Simulate another IP contacting only 2 ports
test_connections.append({
    "Remote IP": "192.168.1.60",
    "Local Port": 80
})

test_connections.append({
    "Remote IP": "192.168.1.60",
    "Local Port": 443
})


# Run the detection engine
alerts = detect_port_scan(test_connections)

print("\n===== IDS DETECTION RESULTS =====\n")

if alerts:

    for alert in alerts:
        print(alert)

else:
    print("No suspicious activity detected.")
