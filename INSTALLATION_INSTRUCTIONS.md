# FreePBX to Dolibarr - Installation Instructions

## Current Status

✅ **Completed:**
- Repository files downloaded to `/root/FreePBXtoDolibarr/`
- Python 3.6.7 is available
- AMI configuration detected (port 5038, user: admin)
- Configuration file created at `/root/FreePBXtoDolibarr/config.ini`
- Systemd service file created at `/etc/systemd/system/freepbx-dolibarr.service`
- Python scripts updated to use `python3.6` explicitly

⚠️ **Pending:**
- Python `requests` library installation
- Dolibarr API configuration
- Agent mappings configuration

## Step 1: Install Python Dependencies

The `requests` library needs to be installed. Try one of these methods:

### Method 1: Using get-pip.py (Recommended)
```bash
cd /root/FreePBXtoDolibarr
curl -sSL https://bootstrap.pypa.io/pip/3.6/get-pip.py -o get-pip-3.6.py
python3.6 get-pip-3.6.py
python3.6 -m pip install requests
```

### Method 2: Using easy_install (if available)
```bash
easy_install-3.6 requests
```

### Method 3: Manual Installation
```bash
cd /root/FreePBXtoDolibarr
python3.6 -m pip install --user requests
```

### Verify Installation
```bash
python3.6 -c "import requests; print('requests version:', requests.__version__)"
```

## Step 2: Configure Dolibarr Settings

Edit `/root/FreePBXtoDolibarr/config.ini`:

```ini
[dolibarr]
base_url = http://YOUR_DOLIBARR_SERVER/api/index.php
api_key = YOUR_DOLIBARR_API_KEY
```

Replace:
- `YOUR_DOLIBARR_SERVER` with your Dolibarr server hostname or IP
- `YOUR_DOLIBARR_API_KEY` with your Dolibarr API key

## Step 3: Configure Agent Mappings

Edit `/root/FreePBXtoDolibarr/config.ini` and add your agent extensions:

```ini
[agents]
1001 = 192.168.1.10:8080
1002 = 192.168.1.11:8080
1003 = 192.168.1.12:8080
```

Format: `extension = agent_machine_ip:port`

The port is typically 8080 (default for `agent_listener.py`).

## Step 4: Test the Configuration

Test AMI connection:
```bash
cd /root/FreePBXtoDolibarr
python3.6 test_connection.py
```

## Step 5: Start the Service

### Option A: Run Manually (for testing)
```bash
cd /root/FreePBXtoDolibarr
python3.6 ami_listener_socket.py
```

### Option B: Use Systemd Service
```bash
systemctl daemon-reload
systemctl start freepbx-dolibarr
systemctl enable freepbx-dolibarr
systemctl status freepbx-dolibarr
```

## Step 6: Deploy Agent Listener on Agent Machines

On each agent's Windows machine:

1. Copy `agent_listener.py` to the agent machine
2. Install Python 3 and requests library
3. Run: `python agent_listener.py`
4. Configure to start on Windows startup (optional)

The agent listener listens on port 8080 by default and opens the browser when requested.

## Monitoring

### View Logs
```bash
tail -f /root/FreePBXtoDolibarr/ami_listener.log
```

### Check Service Status
```bash
systemctl status freepbx-dolibarr
```

### View Systemd Logs
```bash
journalctl -u freepbx-dolibarr -f
```

## Troubleshooting

### AMI Connection Issues
- Verify AMI is enabled: `asterisk -rx "manager show commands"`
- Check AMI config: `cat /etc/asterisk/manager.conf`
- Test connection: `telnet 127.0.0.1 5038`

### Python Import Errors
- Verify Python 3.6: `python3.6 --version`
- Check requests: `python3.6 -c "import requests"`
- Reinstall if needed: `python3.6 -m pip install --upgrade requests`

### Service Won't Start
- Check logs: `journalctl -u freepbx-dolibarr -n 50`
- Verify config file: `cat /root/FreePBXtoDolibarr/config.ini`
- Test manually: `python3.6 /root/FreePBXtoDolibarr/ami_listener_socket.py`

## Files Reference

- **Main Service**: `/root/FreePBXtoDolibarr/ami_listener_socket.py`
- **Configuration**: `/root/FreePBXtoDolibarr/config.ini`
- **Service File**: `/etc/systemd/system/freepbx-dolibarr.service`
- **Log File**: `/root/FreePBXtoDolibarr/ami_listener.log`

## AMI Configuration Found

- Host: `127.0.0.1` (localhost)
- Port: `5038`
- Username: `admin`
- Password: `BuK24Y19B7Gy` (from `/etc/asterisk/manager.conf`)

**Note:** The AMI is configured to only accept connections from localhost (127.0.0.1), which is why the config uses `127.0.0.1` instead of the server's IP address.

