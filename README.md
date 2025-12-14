# FreePBX-Dolibarr Caller ID Integration

This solution automatically displays Dolibarr customer pages when calls arrive via FreePBX to Microsip agents.

## Architecture

The solution uses FreePBX's AMI (Asterisk Manager Interface) to monitor call events, queries Dolibarr's REST API for customer information, and opens the customer page in the agent's browser.

```
External Caller → FreePBX → Routes to Agent (Microsip)
                                    ↓
                    AMI Event (Call Answered)
                                    ↓
                    AMI Listener Service
                                    ↓
                    Query Dolibarr REST API
                    (Search by phone number)
                                    ↓
                    Customer Found? → Yes → Open customer page
                                    ↓ No
                                    Open new customer page
```

## Components

1. **AMI Listener Service** (`ami_listener.py`) - Main service that monitors FreePBX call events
2. **Dolibarr API Client** (`dolibarr_client.py`) - Handles Dolibarr REST API interactions
3. **Agent Browser Opener** (`agent_listener.py`) - Lightweight HTTP server running on agent machines to open browsers
4. **Configuration** (`config.ini`) - Configuration file for all settings

## Installation

### Prerequisites

- Python 3.7+
- FreePBX with AMI enabled
- Dolibarr with REST API enabled
- Network access between FreePBX server and agent machines

### Setup Steps

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure FreePBX AMI:**
   - Log into FreePBX web interface
   - Go to Settings → Asterisk SIP Settings → Manager (AMI)
   - Ensure AMI is enabled
   - Create a new AMI user with read permissions
   - Note the host, port, username, and password

3. **Configure Dolibarr API:**
   - Log into Dolibarr
   - Go to Setup → Other → API
   - Enable REST API
   - Generate an API key
   - Note the Dolibarr URL and API key

4. **Configure the service:**
   - Copy `config.ini.example` to `config.ini`
   - Fill in all configuration values

5. **Set up agent machines:**
   - Run `agent_listener.py` on each agent's Windows machine
   - Configure it to start on Windows startup (optional)

6. **Start the AMI listener service:**
   - Run `ami_listener.py` on the FreePBX server or a VM with network access to both FreePBX and agent machines

## Configuration

Edit `config.ini` with your settings:

```ini
[ami]
host = your-freepbx-server-ip
port = 5038
username = ami_user
password = ami_password

[dolibarr]
base_url = http://your-dolibarr-server/api/index.php
api_key = your_api_key_here

[agents]
# Map agent extensions to their machine IPs
# Format: extension = ip:port
1001 = 192.168.1.10:8080
1002 = 192.168.1.11:8080
1003 = 192.168.1.12:8080

[settings]
# Phone number normalization (remove spaces, dashes, etc.)
normalize_phone = true
# Timeout for Dolibarr API calls (seconds)
api_timeout = 5
```

## Usage

### Running the AMI Listener Service

On the FreePBX server or monitoring VM:
```bash
python ami_listener.py
```

### Running the Agent Listener

On each agent's Windows machine:
```bash
python agent_listener.py
```

Or run as a Windows service using a service wrapper like `nssm`.

## How It Works

1. When a call arrives at FreePBX and is routed to an agent:
   - FreePBX generates AMI events (BridgeEnter, Newchannel)
   - The AMI listener service captures these events
   - Extracts caller ID and agent extension

2. The service queries Dolibarr:
   - Normalizes the phone number (removes formatting)
   - Searches Dolibarr API for customers with matching phone numbers
   - Returns customer ID if found

3. Browser is opened on agent's machine:
   - Service sends HTTP request to agent's listener
   - Agent listener opens browser with customer page URL
   - If no customer found, opens new customer page with phone pre-filled

## Troubleshooting

- **AMI connection fails**: Check FreePBX AMI settings and firewall rules
- **Dolibarr API errors**: Verify API key and base URL, check Dolibarr logs
- **Browser doesn't open**: Ensure agent_listener.py is running on agent machine
- **Wrong agent receives popup**: Check agent extension mapping in config.ini

## Security Notes

- Store API keys securely
- Use HTTPS for Dolibarr API if possible
- Restrict agent listener to localhost or use authentication
- Consider using VPN for agent machine communication

