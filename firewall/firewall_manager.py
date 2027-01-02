import ctypes
import subprocess
import json


def is_admin():
    """Check whether the program is running as administrator."""

    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False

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
    $limit = %d
    Get-NetFirewallRule |
    Select-Object -First $limit Name, DisplayName,
    @{Name='Enabled';Expression={$_.Enabled.ToString()}},
    @{Name='Direction';Expression={$_.Direction.ToString()}},
    @{Name='Action';Expression={$_.Action.ToString()}},
    @{Name='Profile';Expression={$_.Profile.ToString()}} |
    ConvertTo-Json -Compress
    """ % limit

    output = run_powershell(command)

    if not output:
        return []

    rules = json.loads(output)

    if isinstance(rules, dict):
        rules = [rules]

    return rules

def search_firewall_rules(search_term):
    """Search firewall rules by display name."""

    # Escape single quotes to prevent breaking the PowerShell command.
    safe_term = search_term.replace("'", "''")

    command = """
    Get-NetFirewallRule |
    Where-Object { $_.DisplayName -like '*__SEARCH__*' } |
    Select-Object Name, DisplayName,
    @{Name='Enabled';Expression={$_.Enabled.ToString()}},
    @{Name='Direction';Expression={$_.Direction.ToString()}},
    @{Name='Action';Expression={$_.Action.ToString()}},
    @{Name='Profile';Expression={$_.Profile.ToString()}} |
    ConvertTo-Json -Compress
    """

    command = command.replace("__SEARCH__", safe_term)

    output = run_powershell(command)

    if not output:
        return []

    rules = json.loads(output)

    if isinstance(rules, dict):
        rules = [rules]

    return rules


def get_firewall_rule_by_id(rule_id):
    """Retrieve a firewall rule using its exact internal ID."""

    safe_id = rule_id.replace("'", "''")

    command = """
    Get-NetFirewallRule -Name '__RULE_ID__' -ErrorAction SilentlyContinue |
    Select-Object Name, DisplayName,
    @{Name='Enabled';Expression={$_.Enabled.ToString()}},
    @{Name='Direction';Expression={$_.Direction.ToString()}},
    @{Name='Action';Expression={$_.Action.ToString()}} |
    ConvertTo-Json -Compress
    """

    command = command.replace("__RULE_ID__", safe_id)

    output = run_powershell(command)

    if not output:
        return None

    result = json.loads(output)

    if isinstance(result, list):
        return result[0] if result else None

    return result


def change_firewall_rule(rule_id, enabled):
    """Enable or disable a firewall rule using its unique ID."""

    safe_id = rule_id.replace("'", "''")

    # Convert Python boolean into PowerShell boolean.
    powershell_status = "$true" if enabled else "$false"

    command = f"""
    Set-NetFirewallRule -Name '{safe_id}' -Enabled {powershell_status}

    Get-NetFirewallRule -Name '{safe_id}' |
    Select-Object Name, DisplayName, Enabled |
    ConvertTo-Json -Compress
    """

    output = run_powershell(command)

    if not output:
        return None

    result = json.loads(output)

    return result




def main():

    print("\n======================================")
    print("       WINDOWS FIREWALL MANAGER")
    print("======================================")

    try:
        # Step 1: Firewall profiles
        print("\n[1] FIREWALL PROFILE STATUS\n")

        profiles = get_firewall_status()

        for profile in profiles:
            status = "ENABLED" if profile["Enabled"] == "True" else "DISABLED"

            print(f"Profile: {profile['Name']}")
            print(f"Status: {status}")
            print(f"Default Inbound: {profile['DefaultInboundAction']}")
            print(f"Default Outbound: {profile['DefaultOutboundAction']}")
            print("--------------------------------------")

        # Step 2: Firewall rules
        print("\n[2] FIREWALL RULES (FIRST 20)\n")

        rules = get_firewall_rules()

        for rule in rules:
            print(f"Name: {rule['DisplayName']}")
            print(f"Enabled: {rule['Enabled']}")
            print(f"Direction: {rule['Direction']}")
            print(f"Action: {rule['Action']}")
            print(f"Profile: {rule['Profile']}")
            print("--------------------------------------")

        print(f"\nTotal rules displayed: {len(rules)}")

        # Step 3: Search firewall rules
        print("\n[3] SEARCH FIREWALL RULES\n")

        search_term = input("Enter a rule name or keyword: ").strip()

        if search_term:
            matching_rules = search_firewall_rules(search_term)

            if matching_rules:
                print(f"\nFound {len(matching_rules)} matching rules:\n")

                for rule in matching_rules:
                    print(f"Rule ID: {rule['Name']}")
                    print(f"Name: {rule['DisplayName']}")
                    print(f"Enabled: {rule['Enabled']}")
                    print(f"Direction: {rule['Direction']}")
                    print(f"Action: {rule['Action']}")
                    print(f"Profile: {rule['Profile']}")
                    print("--------------------------------------")

            else:
                print("No matching firewall rules found.")

       
        # Step 4: Firewall Rule Management
        print("\n[4] FIREWALL RULE MANAGEMENT\n")

        print("1. Enable a firewall rule")
        print("2. Disable a firewall rule")
        print("0. Skip firewall management")

        choice = input("\nChoose an option: ").strip()

        if choice == "0" or not choice:
            print("\nFirewall management skipped.")

        elif choice in ("1", "2"):

            rule_id = input("\nEnter the exact Rule ID: ").strip()

            if not rule_id:
                print("\nNo Rule ID entered. Operation cancelled.")

            else:
                enabled = choice == "1"

                confirmation = input(
                    f"\nConfirm {'ENABLE' if enabled else 'DISABLE'} "
                    f"for {rule_id}? (yes/no): "
                ).strip().lower()

                if confirmation == "yes":
                    result = change_firewall_rule(rule_id, enabled)

                    if result:
                        print("\nFirewall rule updated successfully.")
                        print(f"Rule: {result['DisplayName']}")
                        print(f"Enabled: {result['Enabled']}")
                    else:
                        print("Rule not found or no result returned.")

                else:
                    print("\nOperation cancelled.")

        else:
            print("\nInvalid choice. No changes made.")


    except (RuntimeError, json.JSONDecodeError, subprocess.TimeoutExpired) as error:
        print(f"Firewall Manager Error: {error}")

    print("\n======================================")
    print("             SCAN COMPLETE")
    print("======================================")


if __name__ == "__main__":
    main()
