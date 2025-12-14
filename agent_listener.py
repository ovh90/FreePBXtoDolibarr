#!/usr/bin/env python3
"""
Agent Browser Listener
Lightweight HTTP server running on agent machines to receive browser open requests
"""

import http.server
import socketserver
import json
import logging
import webbrowser
import urllib.parse
from typing import Optional

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

PORT = 8080


class BrowserOpenHandler(http.server.SimpleHTTPRequestHandler):
    """HTTP handler for opening browser URLs"""
    
    def do_GET(self):
        """Handle GET requests to open browser"""
        try:
            # Parse URL and query parameters
            parsed_path = urllib.parse.urlparse(self.path)
            query_params = urllib.parse.parse_qs(parsed_path.query)
            
            if parsed_path.path == '/open':
                # Get URL from query parameter
                url = query_params.get('url', [None])[0]
                
                if url:
                    # Decode URL
                    url = urllib.parse.unquote(url)
                    logger.info(f"Opening browser with URL: {url}")
                    
                    # Open browser
                    webbrowser.open(url)
                    
                    # Send success response
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    response = {'status': 'success', 'url': url}
                    self.wfile.write(json.dumps(response).encode())
                else:
                    # Missing URL parameter
                    self.send_response(400)
                    self.send_header('Content-type', 'application/json')
                    self.end_headers()
                    response = {'status': 'error', 'message': 'Missing url parameter'}
                    self.wfile.write(json.dumps(response).encode())
            elif parsed_path.path == '/health':
                # Health check endpoint
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                response = {'status': 'ok', 'service': 'agent_listener'}
                self.wfile.write(json.dumps(response).encode())
            else:
                # Unknown endpoint
                self.send_response(404)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                response = {'status': 'error', 'message': 'Not found'}
                self.wfile.write(json.dumps(response).encode())
                
        except Exception as e:
            logger.error(f"Error handling request: {e}")
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            response = {'status': 'error', 'message': str(e)}
            self.wfile.write(json.dumps(response).encode())
    
    def do_POST(self):
        """Handle POST requests to open browser"""
        try:
            if self.path == '/open':
                # Read request body
                content_length = int(self.headers.get('Content-Length', 0))
                body = self.rfile.read(content_length)
                
                # Parse JSON
                data = json.loads(body.decode('utf-8'))
                url = data.get('url')
                
                if url:
                    logger.info(f"Opening browser with URL: {url}")
                    webbrowser.open(url)
                    
                    # Send success response
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    response = {'status': 'success', 'url': url}
                    self.wfile.write(json.dumps(response).encode())
                else:
                    # Missing URL in body
                    self.send_response(400)
                    self.send_header('Content-type', 'application/json')
                    self.end_headers()
                    response = {'status': 'error', 'message': 'Missing url in request body'}
                    self.wfile.write(json.dumps(response).encode())
            else:
                # Unknown endpoint
                self.send_response(404)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                response = {'status': 'error', 'message': 'Not found'}
                self.wfile.write(json.dumps(response).encode())
                
        except Exception as e:
            logger.error(f"Error handling POST request: {e}")
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            response = {'status': 'error', 'message': str(e)}
            self.wfile.write(json.dumps(response).encode())
    
    def log_message(self, format, *args):
        """Override to use our logger"""
        logger.info("%s - - [%s] %s" %
                    (self.client_address[0],
                     self.log_date_time_string(),
                     format % args))


def main():
    """Start the agent listener server"""
    try:
        with socketserver.TCPServer(("", PORT), BrowserOpenHandler) as httpd:
            logger.info(f"Agent listener started on port {PORT}")
            logger.info(f"Waiting for browser open requests...")
            logger.info(f"Health check: http://localhost:{PORT}/health")
            httpd.serve_forever()
    except KeyboardInterrupt:
        logger.info("Shutting down agent listener...")
    except Exception as e:
        logger.error(f"Error starting server: {e}")


if __name__ == "__main__":
    main()

