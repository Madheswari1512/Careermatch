"""
Simple HTTP server to serve the frontend
Run this in addition to the FastAPI backend
"""

import http.server
import socketserver
import os

PORT = 3000
DIRECTORY = "."

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)
    
    def end_headers(self):
        # Add CORS headers
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        super().end_headers()

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    with socketserver.TCPServer(("", PORT), MyHTTPRequestHandler) as httpd:
        print("="*60)
        print("  CareerMatch Frontend Server")
        print("="*60)
        print(f"\nServing at: http://localhost:{PORT}")
        print(f"Open: http://localhost:{PORT}/templates/index.html")
        print("\nMake sure the backend is running at http://localhost:8000")
        print("\nPress Ctrl+C to stop the server")
        print("="*60)
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\nServer stopped.")

if __name__ == "__main__":
    main()
