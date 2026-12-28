
import ipaddress


def detect_port_scan(connections, threshold=10):

    remote_activity = {}

    for conn in connections:

        remote_ip = conn["Remote IP"]
        local_port = conn["Local Port"]

        # Ignore incomplete connection information
        if remote_ip == "N/A":
            continue

        if not isinstance(local_port, int):
            continue

        # Validate IP address
        try:
            ip = ipaddress.ip_address(remote_ip)

        except ValueError:
            continue

        # Ignore localhost connections
        if ip.is_loopback:
            continue

        # Track unique local ports for each remote IP
        if remote_ip not in remote_activity:
            remote_activity[remote_ip] = set()

        remote_activity[remote_ip].add(local_port)

    alerts = []

    # Generate alerts for suspicious port activity
    for remote_ip, ports in remote_activity.items():

        if len(ports) >= threshold:

            alerts.append({
                "Alert": "Possible Port Scan",
                "Remote IP": remote_ip,
                "Ports Contacted": len(ports),
                "Severity": "High"
            })

    return alerts
