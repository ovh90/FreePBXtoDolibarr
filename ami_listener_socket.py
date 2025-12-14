#!/usr/bin/env python3
"""
Alternative FreePBX AMI Listener using raw socket connection
Use this if pyst2 library is not available
"""

import logging
import configparser
import sys
import time
import socket
import requests
import re
from typing import Optional, Dict
from dolibarr_client import DolibarrClient

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ami_listener.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class AMISocketListener:
    """Listens to FreePBX AMI events using raw socket connection"""
    
    def __init__(self, config_path: str = 'config.ini'):
        """Initialize AMI listener with configuration"""
        self.config = configparser.ConfigParser()
        self.config.read(config_path)
        
        # Load AMI configuration
        self.ami_host = self.config.get('ami', 'host')
        self.ami_port = self.config.getint('ami', 'port')
        self.ami_username = self.config.get('ami', 'username')
        self.ami_password = self.config.get('ami', 'password')
        
        # Load Dolibarr configuration
        dolibarr_base_url = self.config.get('dolibarr', 'base_url')
        dolibarr_api_key = self.config.get('dolibarr', 'api_key')
        api_timeout = self.config.getint('settings', 'api_timeout', fallback=5)
        
        # Initialize Dolibarr client
        self.dolibarr = DolibarrClient(
            base_url=dolibarr_base_url,
            api_key=dolibarr_api_key,
            timeout=api_timeout
        )
        
        # Load agent mapping
        self.agent_map = {}
        if self.config.has_section('agents'):
            for extension, address in self.config.items('agents'):
                self.agent_map[extension] = address
        
        # Settings
        self.normalize_phone = self.config.getboolean('settings', 'normalize_phone', fallback=True)
        
        # Track active calls to avoid duplicate processing
        self.active_calls = {}
        
        # Socket connection
        self.sock = None
        self.buffer = ''
    
    def connect(self):
        """Connect to FreePBX AMI"""
        try:
            logger.info(f"Connecting to AMI at {self.ami_host}:{self.ami_port}")
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(10)
            self.sock.connect((self.ami_host, self.ami_port))
            
            # Read welcome message
            welcome = self._read_response()
            logger.debug(f"AMI welcome: {welcome}")
            
            # Login
            login_action = f"Action: Login\r\nUsername: {self.ami_username}\r\nSecret: {self.ami_password}\r\n\r\n"
            self.sock.send(login_action.encode())
            
            response = self._read_response()
            if 'Success' in response or 'Authentication accepted' in response:
                logger.info("Connected to AMI successfully")
                
                # Enable event streaming
                events_action = "Action: Events\r\nEventMask: on\r\n\r\n"
                self.sock.send(events_action.encode())
                event_response = self._read_response()
                logger.debug(f"Event streaming enabled: {event_response}")
                
                return True
            else:
                logger.error(f"AMI login failed: {response}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to connect to AMI: {e}")
            return False
    
    def _read_response(self) -> str:
        """Read AMI response from socket"""
        response = ''
        while True:
            try:
                data = self.sock.recv(4096).decode('utf-8', errors='ignore')
                if not data:
                    break
                response += data
                # AMI responses end with \r\n\r\n
                if '\r\n\r\n' in response:
                    break
            except socket.timeout:
                break
        return response
    
    def _parse_event(self, event_text: str) -> Optional[Dict]:
        """Parse AMI event text into dictionary"""
        event = {}
        for line in event_text.split('\r\n'):
            if ':' in line:
                key, value = line.split(':', 1)
                event[key.strip()] = value.strip()
        return event if event else None
    
    def normalize_phone(self, phone: str) -> str:
        """Normalize phone number"""
        if self.normalize_phone:
            return self.dolibarr.normalize_phone(phone)
        return phone
    
    def get_agent_address(self, extension: str) -> Optional[str]:
        """Get agent machine address from extension"""
        return self.agent_map.get(extension)
    
    def open_browser_on_agent(self, agent_address: str, url: str) -> bool:
        """Send request to agent machine to open browser"""
        try:
            request_url = f"http://{agent_address}/open"
            params = {'url': url}
            
            logger.info(f"Sending browser open request to {agent_address} for URL: {url}")
            
            response = requests.get(request_url, params=params, timeout=2)
            response.raise_for_status()
            
            result = response.json()
            if result.get('status') == 'success':
                logger.info(f"Successfully opened browser on agent machine")
                return True
            else:
                logger.warning(f"Agent returned error: {result.get('message', 'Unknown error')}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to contact agent at {agent_address}: {e}")
            return False
        except Exception as e:
            logger.error(f"Error opening browser on agent: {e}")
            return False
    
    def handle_call_event(self, event: Dict):
        """Handle AMI call events"""
        event_type = event.get('Event', '')
        
        if event_type == 'BridgeEnter':
            caller_id = event.get('CallerIDNum') or event.get('CallerID', '')
            channel1 = event.get('Channel1', '')
            channel2 = event.get('Channel2', '')
            
            agent_extension = None
            for channel in [channel1, channel2]:
                if channel and 'SIP/' in channel:
                    parts = channel.split('/')
                    if len(parts) > 1:
                        extension_part = parts[1].split('-')[0]
                        if extension_part.isdigit():
                            agent_extension = extension_part
                            break
            
            if caller_id and agent_extension:
                call_id = f"{caller_id}_{agent_extension}_{int(time.time())}"
                
                if call_id not in self.active_calls:
                    self.active_calls[call_id] = time.time()
                    logger.info(f"Call event: Caller {caller_id} connected to agent {agent_extension}")
                    self.process_call(caller_id, agent_extension)
                    
                    current_time = time.time()
                    self.active_calls = {
                        k: v for k, v in self.active_calls.items()
                        if current_time - v < 10
                    }
    
    def process_call(self, caller_id: str, agent_extension: str):
        """Process incoming call: search Dolibarr and open browser"""
        normalized_phone = self.normalize_phone(caller_id)
        logger.info(f"Processing call from {caller_id} (normalized: {normalized_phone}) to agent {agent_extension}")
        
        agent_address = self.get_agent_address(agent_extension)
        if not agent_address:
            logger.warning(f"No agent mapping found for extension {agent_extension}")
            return
        
        customer = self.dolibarr.search_customer_by_phone(
            normalized_phone,
            normalize=self.normalize_phone
        )
        
        if customer:
            customer_id = customer.get('id') or customer.get('rowid')
            if customer_id:
                url = self.dolibarr.get_customer_url(customer_id)
                logger.info(f"Found customer ID {customer_id}, opening customer page")
            else:
                url = self.dolibarr.get_new_customer_url(normalized_phone)
                logger.warning("Customer found but no ID, opening new customer page")
        else:
            url = self.dolibarr.get_new_customer_url(normalized_phone)
            logger.info("No customer found, opening new customer page")
        
        self.open_browser_on_agent(agent_address, url)
    
    def run(self):
        """Start listening to AMI events"""
        if not self.connect():
            logger.error("Failed to connect to AMI. Exiting.")
            return
        
        logger.info("Starting AMI event listener...")
        logger.info(f"Monitoring {len(self.agent_map)} agent(s)")
        
        try:
            self.sock.settimeout(1)  # Set timeout for non-blocking reads
            
            while True:
                try:
                    data = self.sock.recv(4096).decode('utf-8', errors='ignore')
                    if not data:
                        logger.warning("Connection closed by server")
                        break
                    
                    self.buffer += data
                    
                    # Process complete events (separated by \r\n\r\n)
                    while '\r\n\r\n' in self.buffer:
                        event_text, self.buffer = self.buffer.split('\r\n\r\n', 1)
                        event = self._parse_event(event_text)
                        if event:
                            self.handle_call_event(event)
                            
                except socket.timeout:
                    # Timeout is expected, continue listening
                    continue
                except Exception as e:
                    logger.error(f"Error reading from socket: {e}")
                    time.sleep(1)
                    
        except KeyboardInterrupt:
            logger.info("Shutting down AMI listener...")
        except Exception as e:
            logger.error(f"Error in AMI listener: {e}")
            raise
        finally:
            if self.sock:
                self.sock.close()


def main():
    """Main entry point"""
    config_path = sys.argv[1] if len(sys.argv) > 1 else 'config.ini'
    
    listener = AMISocketListener(config_path)
    listener.run()


if __name__ == "__main__":
    main()

