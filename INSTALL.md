# Installation Guide

## Prerequisites

- Python 3.7 or higher
- FreePBX with AMI (Asterisk Manager Interface) enabled
- Dolibarr with REST API enabled
- Network access between FreePBX server and agent machines

## Step 1: Install Dependencies

### On Linux (FreePBX server or monitoring VM):

```bash
cd /root/freepbx-dolibarr-integration
pip3 install -r requirements.txt
```

Or use the setup script:
```bash
chmod +x setup.sh
./setup.sh
```

### On Windows (Agent machines):

```powershell
cd C:\path\to\freepbx-dolibarr-integration
pip install -r requirements.txt
```

**Note:** If `pyst2` library installation fails, you can use the alternative `ami_listener_socket.py` which uses raw socket connections instead.

## Step 2: Configure FreePBX AMI

1. Log into FreePBX web interface
2. Navigate to **Settings → Asterisk SIP Settings → Manager (AMI)**
3. Ensure AMI is enabled
4. Create a new AMI user:
   - Go to **Admin → Asterisk Manager Interface**
   - Click "Add Manager"
   - Set username and password
   - Grant read permissions (at minimum: `system`, `call`, `log`)
   - Note the host, port (usually 5038), username, and password

## Step 3: Configure Dolibarr API

1. Log into Dolibarr
2. Navigate to **Setup → Other → API**
3. Enable REST API
4. Generate an API key:
   - Go to **Users → API Keys**
   - Create a new API key
   - Note the API key value
5. Note your Dolibarr base URL (e.g., `http://your-server/dolibarr`)

## Step 4: Configure the Service

1. Copy the example configuration:
   ```bash
   cp config.ini.example config.ini
   ```

2. Edit `config.ini` with your settings:

   ```ini
   [ami]
   host = 192.168.1.100          # FreePBX server IP
   port = 5038                   # AMI port
   username = ami_user           # AMI username
   password = ami_password       # AMI password

   [dolibarr]
   base_url = http://your-dolibarr-server/api/index.php
   api_key = your_api_key_here

   [agents]
   # Map agent extensions to their machine IPs
   1001 = 192.168.1.10:8080
   1002 = 192.168.1.11:8080
   1003 = 192.168.1.12:8080

   [settings]
   normalize_phone = true
   api_timeout = 5
   log_level = INFO
   ```

## Step 5: Set Up Agent Machines

On each agent's Windows machine:

1. Copy the `agent_listener.py` file to the agent's machine
2. Run the agent listener:
   ```powershell
   python agent_listener.py
   ```

3. (Optional) Set up as Windows service:
   - Download NSSM (Non-Sucking Service Manager)
   - Install as service:
     ```powershell
     nssm install AgentListener "C:\Python\python.exe" "C:\path\to\agent_listener.py"
     nssm start AgentListener
     ```

4. Configure Windows Firewall to allow incoming connections on port 8080 (or your chosen port)

5. Note the agent's IP address and update `config.ini` on the server with the mapping

## Step 6: Start the AMI Listener Service

On the FreePBX server or monitoring VM:

1. Run the AMI listener:
   ```bash
   python3 ami_listener.py
   ```

   Or if `pyst2` is not available:
   ```bash
   python3 ami_listener_socket.py
   ```

2. (Optional) Set up as systemd service on Linux:

   Create `/etc/systemd/system/freepbx-dolibarr.service`:
   ```ini
   [Unit]
   Description=FreePBX-Dolibarr Integration Service
   After=network.target

   [Service]
   Type=simple
   User=root
   WorkingDirectory=/root/freepbx-dolibarr-integration
   ExecStart=/usr/bin/python3 /root/freepbx-dolibarr-integration/ami_listener.py
   Restart=always
   RestartSec=10

   [Install]
   WantedBy=multi-user.target
   ```

   Then:
   ```bash
   systemctl daemon-reload
   systemctl enable freepbx-dolibarr
   systemctl start freepbx-dolibarr
   ```

## Testing

1. **Test agent listener:**
   ```bash
   curl http://agent-ip:8080/health
   ```
   Should return: `{"status": "ok", "service": "agent_listener"}`

2. **Test browser opening:**
   ```bash
   curl "http://agent-ip:8080/open?url=http://example.com"
   ```
   Should open a browser on the agent's machine

3. **Test AMI connection:**
   Check the logs when starting `ami_listener.py` - should show "Connected to AMI successfully"

4. **Test with a real call:**
   Make a test call to FreePBX that routes to an agent
   Check logs to see if customer lookup and browser opening occurs

## Troubleshooting

### AMI Connection Issues
- Verify AMI is enabled in FreePBX
- Check firewall rules (port 5038)
- Verify username/password in config.ini
- Check FreePBX logs: `tail -f /var/log/asterisk/full`

### Dolibarr API Issues
- Verify API key is correct
- Check Dolibarr API is enabled
- Test API manually: `curl -H "DOLAPIKEY: your_key" http://dolibarr/api/index.php/thirdparties`
- Check Dolibarr logs

### Browser Not Opening
- Verify agent_listener.py is running on agent machine
- Check Windows Firewall allows port 8080
- Verify agent IP mapping in config.ini
- Test agent listener health endpoint

### Wrong Agent Receives Popup
- Check agent extension mapping in config.ini
- Verify extension numbers match FreePBX configuration
- Check AMI events in logs to see which extension is detected

## Security Considerations

1. **API Keys**: Store securely, don't commit to version control
2. **Network**: Use VPN or secure network for agent communication
3. **Firewall**: Restrict agent listener to localhost or use authentication
4. **HTTPS**: Use HTTPS for Dolibarr API if possible
5. **AMI Access**: Restrict AMI access to specific IPs if possible

