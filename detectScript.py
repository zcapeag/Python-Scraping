import subprocess
import time
from alerts_in_ua import Client as AlertsClient

# Signal CLI setup
sender_number = "+380935417097"
group_id = "eF7KUFq3wxUy4+XEQSib/+ya3HUo64Gvg/ke2fRl5g4="
signal_cli_path = "/opt/homebrew/bin/signal-cli"

SYNC_INTERVAL = 300  # seconds (5 minutes)


def sync_signal_cli():
    """Pull latest messages, contacts, and group state to avoid stale group info."""
    print("🔄 Syncing Signal CLI group state...")
    try:
        result = subprocess.run(
            [signal_cli_path, "-u", sender_number, "receive"],
            text=True,
            capture_output=True,
            check=True
        )
        if result.stdout:
            print("Signal CLI output:", result.stdout)
        if result.stderr:
            print("Signal CLI errors:", result.stderr)
        print("✅ Group state synced.")
    except subprocess.CalledProcessError as e:
        print("⚠️ Failed to sync Signal CLI.")
        print("Error output:", e.stderr)


def send_signal_message(message):
    """Send a message to the configured Signal group."""
    try:
        print(f"📤 Sending to group {group_id}: {message}")
        result = subprocess.run(
            [
                signal_cli_path,
                "-u", sender_number,
                "send",
                "-g", group_id,
                "-m", message
            ],
            text=True,
            capture_output=True,
            check=True
        )
        if result.stdout:
            print("Signal CLI output:", result.stdout)
        if result.stderr:
            print("Signal CLI errors:", result.stderr)
        print("✅ Message sent successfully.")
    except subprocess.CalledProcessError as e:
        print("⚠️ Failed to send Signal message.")
        print("Error output:", e.stderr)


def kyiv_status():
    """Get current air raid alert status for Kyiv."""
    alerts_client = AlertsClient(token="04667af46bfdc53c972ec914e4cb96a7f456c220ab2203")
    status = alerts_client.get_air_raid_alert_status(31)
    status_str = str(status)

    if status_str.startswith("no_alert:"):
        return "no_alert"
    elif status_str.startswith("active:"):
        return "active"
    else:
        return "unknown"


def main():
    # Initial sync before starting
    sync_signal_cli()

    last_status = None
    alert_sent = False
    last_sync_time = time.time()

    print("Air Raid Bot started. Monitoring Kyiv...")

    while True:
        # Check if it's time to re-sync
        if time.time() - last_sync_time >= SYNC_INTERVAL:
            sync_signal_cli()
            last_sync_time = time.time()

        # Check Kyiv alert status
        current_status = kyiv_status()

        if current_status != last_status:
            print(f"\n🔄 Status change detected: {last_status} → {current_status}")
            if current_status == "active":
                send_signal_message(" 🔴 Kyiv city — Air Raid Active")
                alert_sent = True
            elif current_status == "no_alert" and alert_sent:
                send_signal_message("🟢 Kyiv city — Air Raid Over ")
                alert_sent = False
            last_status = current_status
        else:
            print(".", end="", flush=True)  # Heartbeat dot

        time.sleep(10)


if __name__ == "__main__":
    main()