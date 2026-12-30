
import subprocess
import json


def run_powershell(command):
    """Execute a PowerShell command and return its output."""

    result = subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-Command",
            command
        ],
        capture_output=True,
        text=True,
        timeout=30
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "PowerShell command failed.")

    return result.stdout.strip()



def get_firewall_status():
    """Retrieve readable Windows Firewall profile information."""

    command = """
    Get-NetFirewallProfile |
    Select-Object Name,
    @{Name='Enabled';Expression={$_.Enabled.ToString()}},
    @{Name='DefaultInboundAction';Expression={$_.DefaultInboundAction.ToString()}},
    @{Name='DefaultOutboundAction';Expression={$_.DefaultOutboundAction.ToString()}} |
    ConvertTo-Json -Compress
    """

    output = run_powershell(command)
    profiles = json.loads(output)

    if isinstance(profiles, dict):
        profiles = [profiles]

    return profiles



def get_firewall_rules(limit=20):
    """Retrieve readable Windows Firewall rules."""

    command = """
    Get-NetFirewallRule |
    Select-Object -First 20 DisplayName,
    @{Name='Enabled';Expression={$_.Enabled.ToString()}},
    @{Name='Direction';Expression={$_.Direction.ToString()}},
    @{Name='Action';Expression={$_.Action.ToString()}},
    @{Name='Profile';Expression={$_.Profile.ToString()}} |
    ConvertTo-Json -Compress
    """

    output = run_powershell(command)

    if not output:
        return []

    rules = json.loads(output)

    if isinstance(rules, dict):
        rules = [rules]

    return rules


def main():

    print("\\n======================================")
    print("       WINDOWS FIREWALL MANAGER")
    print("======================================")

    try:
        # Step 1: Firewall profiles
        print("\\n[1] FIREWALL PROFILE STATUS\\n")

        profiles = get_firewall_status()

        for profile in profiles:
            status = "ENABLED" if profile["Enabled"] else "DISABLED"

            print(f"Profile: {profile['Name']}")
            print(f"Status: {status}")
            print(f"Default Inbound: {profile['DefaultInboundAction']}")
            print(f"Default Outbound: {profile['DefaultOutboundAction']}")
            print("--------------------------------------")

        # Step 2: Firewall rules
        print("\\n[2] FIREWALL RULES (FIRST 20)\\n")

        rules = get_firewall_rules()

        for rule in rules:
            print(f"Name: {rule['DisplayName']}")
            print(f"Enabled: {rule['Enabled']}")
            print(f"Direction: {rule['Direction']}")
            print(f"Action: {rule['Action']}")
            print(f"Profile: {rule['Profile']}")
            print("--------------------------------------")

        print(f"\\nTotal rules displayed: {len(rules)}")

    except (RuntimeError, json.JSONDecodeError, subprocess.TimeoutExpired) as error:
        print(f"Firewall Manager Error: {error}")

    print("\\n======================================")
    print("             SCAN COMPLETE")
    print("======================================")


if __name__ == "__main__":
    main()
