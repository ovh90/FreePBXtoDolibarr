#!/usr/bin/env python3
"""
Test script to verify FreePBX AMI and Dolibarr API connections
"""

import sys
import configparser
import requests
import socket

def test_ami_connection(host, port, username, password):
    """Test AMI connection"""
    print("Testing AMI connection...")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect((host, port))
        
        # Read welcome
        welcome = sock.recv(4096).decode('utf-8', errors='ignore')
        print(f"  ✓ Connected to AMI server")
        
        # Try login
        login = f"Action: Login\r\nUsername: {username}\r\nSecret: {password}\r\n\r\n"
        sock.send(login.encode())
        response = sock.recv(4096).decode('utf-8', errors='ignore')
        
        if 'Success' in response or 'Authentication accepted' in response:
            print(f"  ✓ AMI authentication successful")
            sock.close()
            return True
        else:
            print(f"  ✗ AMI authentication failed: {response[:200]}")
            sock.close()
            return False
            
    except socket.timeout:
        print(f"  ✗ Connection timeout")
        return False
    except ConnectionRefusedError:
        print(f"  ✗ Connection refused - check if AMI is enabled")
        return False
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False

def test_dolibarr_api(base_url, api_key):
    """Test Dolibarr API connection"""
    print("Testing Dolibarr API connection...")
    try:
        headers = {
            'DOLAPIKEY': api_key,
            'Content-Type': 'application/json'
        }
        
        # Test basic API endpoint
        test_url = f"{base_url.rstrip('/')}/thirdparties"
        params = {'limit': 1}
        
        response = requests.get(test_url, headers=headers, params=params, timeout=5)
        
        if response.status_code == 200:
            print(f"  ✓ Dolibarr API connection successful")
            try:
                data = response.json()
                print(f"  ✓ API response format valid")
                return True
            except:
                print(f"  ⚠ API responded but response is not JSON")
                return False
        elif response.status_code == 401:
            print(f"  ✗ Authentication failed - check API key")
            return False
        elif response.status_code == 404:
            print(f"  ✗ API endpoint not found - check base_url")
            return False
        else:
            print(f"  ✗ API returned status {response.status_code}: {response.text[:200]}")
            return False
            
    except requests.exceptions.ConnectionError:
        print(f"  ✗ Cannot connect to Dolibarr server - check base_url")
        return False
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False

def test_agent_listener(agent_address):
    """Test agent listener connection"""
    print(f"Testing agent listener at {agent_address}...")
    try:
        health_url = f"http://{agent_address}/health"
        response = requests.get(health_url, timeout=2)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'ok':
                print(f"  ✓ Agent listener is running")
                return True
            else:
                print(f"  ✗ Agent listener returned unexpected status")
                return False
        else:
            print(f"  ✗ Agent listener returned status {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print(f"  ✗ Cannot connect to agent listener - is it running?")
        return False
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False

def main():
    """Main test function"""
    config_path = sys.argv[1] if len(sys.argv) > 1 else 'config.ini'
    
    print("FreePBX-Dolibarr Integration Connection Test")
    print("=" * 50)
    print()
    
    try:
        config = configparser.ConfigParser()
        config.read(config_path)
        
        if not config.sections():
            print(f"Error: Could not read config file: {config_path}")
            return
        
        # Test AMI
        ami_host = config.get('ami', 'host')
        ami_port = config.getint('ami', 'port')
        ami_username = config.get('ami', 'username')
        ami_password = config.get('ami', 'password')
        
        ami_ok = test_ami_connection(ami_host, ami_port, ami_username, ami_password)
        print()
        
        # Test Dolibarr
        dolibarr_base_url = config.get('dolibarr', 'base_url')
        dolibarr_api_key = config.get('dolibarr', 'api_key')
        
        dolibarr_ok = test_dolibarr_api(dolibarr_base_url, dolibarr_api_key)
        print()
        
        # Test agent listeners
        if config.has_section('agents'):
            print("Testing agent listeners...")
            agents_ok = True
            for extension, address in config.items('agents'):
                if not test_agent_listener(address):
                    agents_ok = False
                print()
            
            if agents_ok:
                print("  ✓ All agent listeners are accessible")
            else:
                print("  ⚠ Some agent listeners are not accessible")
        else:
            print("  ⚠ No agents configured")
        print()
        
        # Summary
        print("Summary:")
        print("=" * 50)
        print(f"AMI Connection:        {'✓ OK' if ami_ok else '✗ FAILED'}")
        print(f"Dolibarr API:          {'✓ OK' if dolibarr_ok else '✗ FAILED'}")
        print()
        
        if ami_ok and dolibarr_ok:
            print("All critical connections are working!")
            print("You can start the AMI listener service.")
        else:
            print("Please fix the connection issues above before starting the service.")
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

