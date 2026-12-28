
import psutil
from datetime import datetime


def get_network_connections():

    connections = []

    # Retrieve TCP and UDP network connections
    for conn in psutil.net_connections(kind="inet"):

        # Get local address
        if conn.laddr:
            local_ip = conn.laddr.ip
            local_port = conn.laddr.port
        else:
            local_ip = "N/A"
            local_port = "N/A"

        # Get remote address
        if conn.raddr:
            remote_ip = conn.raddr.ip
            remote_port = conn.raddr.port
        else:
            remote_ip = "N/A"
            remote_port = "N/A"

        # Identify the application
        process_name = "Unknown"

        if conn.pid:
            try:
                process_name = psutil.Process(conn.pid).name()
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

        # Store connection information
        connections.append({
            "Time": datetime.now().strftime("%H:%M:%S"),
            "Process": process_name,
            "PID": conn.pid,
            "Local IP": local_ip,
            "Local Port": local_port,
            "Remote IP": remote_ip,
            "Remote Port": remote_port,
            "Status": conn.status
        })

    return connections


# Run the monitor
if __name__ == "__main__":

    results = get_network_connections()

    print("\n===== WINDOWS NETWORK MONITOR =====\n")

    for connection in results:
        print(connection)
