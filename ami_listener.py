#!/usr/bin/env python3
"""
FreePBX AMI Listener Service
Monitors call events and triggers Dolibarr customer lookup
"""

import logging
import configparser
import sys
import time
import requests
from typing import Optional, Dict
from pyst2 import Manager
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


class AMIListener:
    """Listens to FreePBX AMI events and handles call routing"""
    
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
        
        # AMI manager connection
        self.manager = None
    
    def connect(self):
        """Connect to FreePBX AMI"""
        try:
            logger.info(f"Connecting to AMI at {self.ami_host}:{self.ami_port}")
            self.manager = Manager(
                host=self.ami_host,
                port=self.ami_port,
                username=self.ami_username,
                secret=self.ami_password
            )
            logger.info("Connected to AMI successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to AMI: {e}")
            return False
    
    def normalize_phone(self, phone: str) -> str:
        """Normalize phone number"""
        if self.normalize_phone:
            return self.dolibarr.normalize_phone(phone)
        return phone
    
    def get_agent_address(self, extension: str) -> Optional[str]:
        """Get agent machine address from extension"""
        return self.agent_map.get(extension)
    
    def open_browser_on_agent(self, agent_address: str, url: str) -> bool:
        """
        Send request to agent machine to open browser
        
        Args:
            agent_address: Agent machine address (ip:port)
            url: URL to open
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Construct request URL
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
        """
        Handle AMI call events
        
        Args:
            event: AMI event dictionary
        """
        event_type = event.get('Event')
        
        # We're interested in BridgeEnter events which indicate a call is connected
        # Also Newchannel events for incoming calls
        if event_type == 'BridgeEnter':
            # Call has been bridged (connected)
            caller_id = event.get('CallerIDNum') or event.get('CallerID')
            channel1 = event.get('Channel1', '')
            channel2 = event.get('Channel2', '')
            
            # Extract extension from channel (format: SIP/1001-00000001)
            agent_extension = None
            for channel in [channel1, channel2]:
                if channel and 'SIP/' in channel:
                    # Extract extension (e.g., SIP/1001-00000001 -> 1001)
                    parts = channel.split('/')
                    if len(parts) > 1:
                        extension_part = parts[1].split('-')[0]
                        if extension_part.isdigit():
                            agent_extension = extension_part
                            break
            
            if caller_id and agent_extension:
                # Create unique call ID to avoid duplicate processing
                call_id = f"{caller_id}_{agent_extension}_{int(time.time())}"
                
                if call_id not in self.active_calls:
                    self.active_calls[call_id] = time.time()
                    logger.info(f"Call event: Caller {caller_id} connected to agent {agent_extension}")
                    self.process_call(caller_id, agent_extension)
                    
                    # Clean up old call records (older than 10 seconds)
                    current_time = time.time()
                    self.active_calls = {
                        k: v for k, v in self.active_calls.items()
                        if current_time - v < 10
                    }
        
        elif event_type == 'Newchannel' and event.get('ChannelState') == '6':
            # Channel is up (call answered)
            # This is an alternative event we can use
            caller_id = event.get('CallerIDNum') or event.get('CallerID')
            channel = event.get('Channel', '')
            
            if caller_id and 'SIP/' in channel:
                # Extract extension
                parts = channel.split('/')
                if len(parts) > 1:
                    extension_part = parts[1].split('-')[0]
                    if extension_part.isdigit():
                        agent_extension = extension_part
                        call_id = f"{caller_id}_{agent_extension}_{int(time.time())}"
                        
                        if call_id not in self.active_calls:
                            self.active_calls[call_id] = time.time()
                            logger.info(f"New channel: Caller {caller_id} to agent {agent_extension}")
                            self.process_call(caller_id, agent_extension)
    
    def process_call(self, caller_id: str, agent_extension: str):
        """
        Process incoming call: search Dolibarr and open browser
        
        Args:
            caller_id: Caller's phone number
            agent_extension: Agent's extension number
        """
        # Normalize caller ID
        normalized_phone = self.normalize_phone(caller_id)
        logger.info(f"Processing call from {caller_id} (normalized: {normalized_phone}) to agent {agent_extension}")
        
        # Get agent machine address
        agent_address = self.get_agent_address(agent_extension)
        if not agent_address:
            logger.warning(f"No agent mapping found for extension {agent_extension}")
            return
        
        # Search Dolibarr for customer
        customer = self.dolibarr.search_customer_by_phone(
            normalized_phone,
            normalize=self.normalize_phone
        )
        
        # Determine URL to open
        if customer:
            customer_id = customer.get('id') or customer.get('rowid')
            if customer_id:
                url = self.dolibarr.get_customer_url(customer_id)
                logger.info(f"Found customer ID {customer_id}, opening customer page")
            else:
                # Customer found but no ID - open new customer page with phone
                url = self.dolibarr.get_new_customer_url(normalized_phone)
                logger.warning("Customer found but no ID, opening new customer page")
        else:
            # No customer found - open new customer page with phone pre-filled
            url = self.dolibarr.get_new_customer_url(normalized_phone)
            logger.info("No customer found, opening new customer page")
        
        # Open browser on agent's machine
        self.open_browser_on_agent(agent_address, url)
    
    def run(self):
        """Start listening to AMI events"""
        if not self.connect():
            logger.error("Failed to connect to AMI. Exiting.")
            return
        
        logger.info("Starting AMI event listener...")
        logger.info(f"Monitoring {len(self.agent_map)} agent(s)")
        
        try:
            # Register for events
            self.manager.register_event('*', self.handle_call_event)
            
            # Keep running
            logger.info("AMI listener is running. Press Ctrl+C to stop.")
            while True:
                time.sleep(1)
                
        except KeyboardInterrupt:
            logger.info("Shutting down AMI listener...")
        except Exception as e:
            logger.error(f"Error in AMI listener: {e}")
            raise
        finally:
            if self.manager:
                self.manager.logoff()


def main():
    """Main entry point"""
    config_path = sys.argv[1] if len(sys.argv) > 1 else 'config.ini'
    
    listener = AMIListener(config_path)
    listener.run()


if __name__ == "__main__":
    main()

