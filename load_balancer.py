## curl http://localhost:8080  - check load balancer from terminal without browser.
## for i in {1..6}; do curl -s http://localhost:8080; echo; done   
## // This will send 6 requests to the load balancer and print the responses. 
## algorithm: Round Robin Load Balancer 

from http.server import BaseHTTPRequestHandler, HTTPServer
import requests

# רשימת השרתים הפנימיים
servers = [
    "http://localhost:5001",
    "http://localhost:5002",
    "http://localhost:5003"
]

# משתנה גלובלי לספירה
index = 0

class LoadBalancerHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        global index

        # בחר את השרת הבא ברשימה (Round Robin)
        target_server = servers[index % len(servers)]
        index += 1

        try:
            # שלח בקשה לשרת הנבחר
            response = requests.get(target_server)
            content = response.text

            # החזר את התשובה ללקוח
            self.send_response(200)
            self.end_headers()
            self.wfile.write(content.encode())

            print(f"Forwarded request to {target_server}")

        except requests.exceptions.RequestException:
            # אם אחד השרתים נפל, החזר שגיאה
            self.send_response(502)
            self.end_headers()
            self.wfile.write(b"Server unavailable")

def run():
    print("Load Balancer running on port 8080...")
    server = HTTPServer(("0.0.0.0", 8080), LoadBalancerHandler)
    server.serve_forever()

if __name__ == "__main__":
    run()
