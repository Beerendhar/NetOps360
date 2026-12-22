
import unittest
from unittest.mock import patch, Mock

from monitor import ping_device


class TestNetworkMonitoring(unittest.TestCase):

    def test_invalid_ip_address(self):
        result = ping_device("invalid-ip")

        self.assertEqual(result["status"], "Offline")
        self.assertEqual(result["packet_loss"], 100)

    @patch("monitor.subprocess.run")
    def test_successful_ping(self, mock_run):

        mock_run.return_value = Mock(
            stdout=(
                "Packets: Sent = 4, Received = 4, Lost = 0 (0% loss)\n"
                "Approximate round trip times:\n"
                "Minimum = 0ms, Maximum = 1ms, Average = 0ms"
            ),
            stderr="",
            returncode=0
        )

        result = ping_device("127.0.0.1")

        self.assertEqual(result["status"], "Online")
        self.assertEqual(result["packet_loss"], 0)
        self.assertEqual(result["packets_received"], 4)
        self.assertEqual(result["response_time"], 0.0)

    @patch("monitor.subprocess.run")
    def test_ping_timeout(self, mock_run):

        import subprocess

        mock_run.side_effect = subprocess.TimeoutExpired(
            cmd="ping",
            timeout=10
        )

        result = ping_device("192.0.2.1")

        self.assertEqual(result["status"], "Offline")
        self.assertEqual(result["packet_loss"], 100)


if __name__ == "__main__":
    unittest.main()
