
import subprocess
import ipaddress
import re


PACKETS_TO_SEND = 4
PING_TIMEOUT = 1500


def ping_device(ip_address):
    try:
        # Validate IP address
        ipaddress.ip_address(ip_address)

        result = subprocess.run(
            [
                "ping",
                "-n",
                str(PACKETS_TO_SEND),
                "-w",
                str(PING_TIMEOUT),
                ip_address
            ],
            capture_output=True,
            text=True,
            errors="replace",
            timeout=10
        )

        output = result.stdout + result.stderr

        # Extract received packets
        received_match = re.search(
            r"Received\s*=\s*(\d+)",
            output,
            re.IGNORECASE
        )

        # Extract packet loss
        loss_match = re.search(
            r"\((\d+)%\s*loss\)",
            output,
            re.IGNORECASE
        )

        # Extract average latency
        latency_match = re.search(
            r"Average\s*=\s*(\d+)\s*ms",
            output,
            re.IGNORECASE
        )

        packets_received = (
            int(received_match.group(1))
            if received_match else 0
        )

        packet_loss = (
            int(loss_match.group(1))
            if loss_match
            else round(
                ((PACKETS_TO_SEND - packets_received)
                 / PACKETS_TO_SEND) * 100
            )
        )

        response_time = (
            float(latency_match.group(1))
            if latency_match and packets_received > 0
            else None
        )

        return {
            "status": (
                "Online" if packets_received > 0 else "Offline"
            ),
            "response_time": response_time,
            "packet_loss": packet_loss,
            "packets_sent": PACKETS_TO_SEND,
            "packets_received": packets_received
        }

    except (
        ValueError,
        subprocess.TimeoutExpired,
        FileNotFoundError,
        OSError
    ):

        return {
            "status": "Offline",
            "response_time": None,
            "packet_loss": 100,
            "packets_sent": PACKETS_TO_SEND,
            "packets_received": 0
        }
