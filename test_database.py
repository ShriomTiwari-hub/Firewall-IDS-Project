
from database.database import (
    create_database,
    save_connections,
    save_alerts,
    get_recent_alerts
)

# Create database
create_database()

# Sample connection
connections = [
    {
        "Process": "firefox.exe",
        "PID": 1234,
        "Local IP": "192.168.1.10",
        "Local Port": 51234,
        "Remote IP": "8.8.8.8",
        "Remote Port": 443,
        "Status": "ESTABLISHED"
    }
]

# Sample security alert
alerts = [
    {
        "Alert": "Possible Port Scan",
        "Remote IP": "192.168.1.50",
        "Ports Contacted": 12,
        "Severity": "High"
    }
]

# Save records
save_connections(connections)
save_alerts(alerts)

# Retrieve alerts
results = get_recent_alerts()

print("\n===== DATABASE TEST =====")

for result in results:
    print(result)

print("\nDatabase test completed!")
