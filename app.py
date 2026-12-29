
from monitoring.network_monitor import get_network_connections
from detection.ids_engine import detect_port_scan

from database.database import (
    create_database,
    save_connections,
    save_alerts
)


def main():

    print("\n===================================")
    print("     WINDOWS FIREWALL & IDS")
    print("===================================\n")

    # Initialize database
    create_database()

    # Step 1: Collect network connections
    print("[1] Collecting network connections...\n")

    connections = get_network_connections()

    print(f"Total connections detected: {len(connections)}")

    # Save connections to database
    save_connections(connections)

    # Step 2: Display connections
    print("\n[2] Network Connection Details\n")

    for conn in connections:

        print(
            f"Process: {conn['Process']} | "
            f"Remote IP: {conn['Remote IP']} | "
            f"Local Port: {conn['Local Port']} | "
            f"Status: {conn['Status']}"
        )

    # Step 3: Run IDS detection
    print("\n[3] Running IDS Detection...\n")

    alerts = detect_port_scan(connections)

    # Step 4: Display and save alerts
    if alerts:

        print("!!! SECURITY ALERTS !!!\n")

        for alert in alerts:
            print(alert)

        save_alerts(alerts)

    else:

        print("No suspicious port-scan patterns detected.")

    print("\n===================================")
    print("          SCAN COMPLETE")
    print("===================================")


if __name__ == "__main__":
    main()
