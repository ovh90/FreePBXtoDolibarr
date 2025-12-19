# FreePBX to Dolibarr Deployment Status

## Completed Steps

1. ✅ **Repository Downloaded**
   - All Python files downloaded from GitHub
   - Location: `/root/FreePBXtoDolibarr/`

2. ✅ **Python 3.6 Available**
   - Python 3.6.7 is installed and working
   - Path: `/usr/bin/python3.6`

3. ✅ **AMI Configuration Found**
   - AMI is enabled on port 5038
   - Username: `admin`
   - Password: `BuK24Y19B7Gy`
   - Host: `127.0.0.1` (localhost only - configured in `/etc/asterisk/manager.conf`)

4. ✅ **Configuration File Created**
   - `config.ini` created with AMI settings
   - Location: `/root/FreePBXtoDolibarr/config.ini`

## Pending Steps

### 1. Install Python Dependencies
Run the installation script:
```bash
cd /root/FreePBXtoDolibarr
./install_requests.sh
```

Or manually:
```bash
cd /root/FreePBXtoDolibarr
python3.6 get-pip.py
python3.6 -m pip install requests
```

### 2. Configure Dolibarr Settings
Edit `/root/FreePBXtoDolibarr/config.ini` and update:
- `base_url`: Your Dolibarr server API URL (e.g., `http://dolibarr-server/api/index.php`)
- `api_key`: Your Dolibarr API key

### 3. Configure Agent Mappings
Edit `/root/FreePBXtoDolibarr/config.ini` and add agent extensions:
```ini
[agents]
1001 = 192.168.1.10:8080
1002 = 192.168.1.11:8080
# Add more agents as needed
```

### 4. Test AMI Connection
```bash
cd /root/FreePBXtoDolibarr
python3.6 test_connection.py
```

### 5. Start AMI Listener Service
Using the socket-based listener (no pyst2 required):
```bash
cd /root/FreePBXtoDolibarr
python3.6 ami_listener_socket.py
```

Or use systemd service (after creating it):
```bash
systemctl start freepbx-dolibarr
systemctl enable freepbx-dolibarr
```

## Files Structure

```
/root/FreePBXtoDolibarr/
├── ami_listener.py          # AMI listener (requires pyst2)
├── ami_listener_socket.py   # AMI listener (socket-based, no pyst2)
├── dolibarr_client.py       # Dolibarr API client
├── agent_listener.py        # Agent browser opener (for agent machines)
├── test_connection.py       # Connection test script
├── config.ini               # Configuration file (created)
├── config.ini.example       # Configuration template
├── requirements.txt         # Python dependencies
├── install_requests.sh      # Installation script (created)
└── DEPLOYMENT_STATUS.md     # This file
```

## Service Setup

A systemd service file has been created at:
`/etc/systemd/system/freepbx-dolibarr.service`

To use it:
```bash
systemctl daemon-reload
systemctl start freepbx-dolibarr
systemctl enable freepbx-dolibarr
systemctl status freepbx-dolibarr
```

## Logs

Logs will be written to:
- `/root/FreePBXtoDolibarr/ami_listener.log`

View logs:
```bash
tail -f /root/FreePBXtoDolibarr/ami_listener.log
```

## Next Steps

1. Complete dependency installation
2. Update Dolibarr configuration in `config.ini`
3. Add agent mappings in `config.ini`
4. Test the connection
5. Start the service
6. Deploy `agent_listener.py` on agent machines

