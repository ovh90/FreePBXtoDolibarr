# Quick Start Guide

## Prerequisites Check

- [ ] Python 3.7+ installed
- [ ] FreePBX with AMI enabled
- [ ] Dolibarr with REST API enabled
- [ ] Network access between systems

## 5-Minute Setup

### 1. Install Dependencies

```bash
cd /root/freepbx-dolibarr-integration
pip3 install -r requirements.txt
```

### 2. Configure

```bash
cp config.ini.example config.ini
# Edit config.ini with your settings
```

**Minimum required settings:**
- `[ami]` section: FreePBX AMI connection details
- `[dolibarr]` section: Dolibarr API URL and key
- `[agents]` section: At least one agent extension mapping

### 3. Test Connections

```bash
python3 test_connection.py
```

Fix any connection issues before proceeding.

### 4. Start Agent Listener (on each agent's Windows machine)

```powershell
python agent_listener.py
```

Keep this running. Optionally set up as Windows service.

### 5. Start AMI Listener (on FreePBX server or monitoring VM)

```bash
python3 ami_listener.py
```

Or if `pyst2` is not available:
```bash
python3 ami_listener_socket.py
```

## Testing

1. Make a test call to FreePBX that routes to an agent
2. Check logs - should show:
   - Call event detected
   - Dolibarr search performed
   - Browser opened on agent machine

## Troubleshooting

**No browser opens:**
- Check agent_listener.py is running on agent machine
- Verify agent IP mapping in config.ini
- Test agent listener: `curl http://agent-ip:8080/health`

**AMI connection fails:**
- Verify AMI is enabled in FreePBX
- Check firewall allows port 5038
- Verify credentials in config.ini

**Dolibarr search fails:**
- Test API manually: `curl -H "DOLAPIKEY: key" http://dolibarr/api/index.php/thirdparties`
- Verify API key is correct
- Check Dolibarr API is enabled

## Next Steps

- Set up as system service (see INSTALL.md)
- Configure Windows startup for agent listener
- Review ARCHITECTURE.md for detailed understanding
- Customize phone number normalization if needed

