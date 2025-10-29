from http.server import BaseHTTPRequestHandler, HTTPServer
import requests
import time
from threading import Thread

# List of backend servers
servers = [
    "http://localhost:5001",
    "http://localhost:5002",
    "http://localhost:5003"
]

# Track server health status
server_status = {s: True for s in servers}
index = 0


def check_server_health(server):
    """Check if a server is alive."""
    try:
        response = requests.get(server, timeout=0.5)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False


class LoadBalancerHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        global index

        # Get only active servers
        active_servers = [s for s in servers if server_status[s]]
        if not active_servers:
            self.send_response(503)
            self.end_headers()
            self.wfile.write(b"No servers available")
            print("❌ No servers available!")
            return

        # Select target server (Round Robin)
        target_server = active_servers[index % len(active_servers)]
        index += 1

        try:
            # Forward request to target server
            response = requests.get(target_server, timeout=1)
            content = response.text

            # Send response back to client
            self.send_response(200)
            self.end_headers()
            self.wfile.write(content.encode())

            print(f"✅ Forwarded to {target_server}")

        except requests.exceptions.RequestException:
            # Mark server as down if unreachable
            server_status[target_server] = False
            print(f"⚠️  {target_server} is down — skipping")
            self.send_response(502)
            self.end_headers()
            self.wfile.write(b"Server unavailable")


def run_health_checks():
    """Periodically check all server statuses."""
    while True:
        for s in servers:
            alive = check_server_health(s)
            server_status[s] = alive
        time.sleep(2)  # check every 2 seconds


def run():
    # Start background thread for health checks
    Thread(target=run_health_checks, daemon=True).start()

    print("🩺 Load Balancer with Health Checks running on port 8080...")
    server = HTTPServer(("0.0.0.0", 8080), LoadBalancerHandler)
    server.serve_forever()


if __name__ == "__main__":
    run()
