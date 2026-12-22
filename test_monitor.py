
from monitor import ping_device

result = ping_device("127.0.0.1")

print("Network Monitoring Result")
print("-------------------------")
print("Status:", result["status"])
print("Average Latency:", result["response_time"], "ms")
print("Packet Loss:", result["packet_loss"], "%")
print("Packets Sent:", result["packets_sent"])
print("Packets Received:", result["packets_received"])
print("Full Result:", result)