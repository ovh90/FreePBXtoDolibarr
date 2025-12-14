#!/bin/bash
# Setup script for FreePBX-Dolibarr Integration

echo "FreePBX-Dolibarr Integration Setup"
echo "==================================="
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version || { echo "Error: Python 3 is required"; exit 1; }

# Install dependencies
echo "Installing Python dependencies..."
pip3 install -r requirements.txt || { echo "Error: Failed to install dependencies"; exit 1; }

# Create config file if it doesn't exist
if [ ! -f config.ini ]; then
    echo "Creating config.ini from example..."
    cp config.ini.example config.ini
    echo "Please edit config.ini with your settings before running the service."
else
    echo "config.ini already exists, skipping..."
fi

echo ""
echo "Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit config.ini with your FreePBX AMI and Dolibarr API settings"
echo "2. Configure agent mappings in config.ini"
echo "3. Start agent_listener.py on each agent's Windows machine"
echo "4. Start ami_listener.py on the FreePBX server or monitoring VM"
echo ""

