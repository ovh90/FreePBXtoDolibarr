# Architecture Documentation

## System Overview

The FreePBX-Dolibarr integration automatically displays customer pages in Dolibarr when calls arrive via FreePBX to Microsip agents.

## Component Architecture

```
┌─────────────┐
│ External    │
│ Caller      │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  FreePBX    │
│  Server     │
└──────┬──────┘
       │
       ├─────────────────┐
       │                 │
       ▼                 ▼
┌─────────────┐    ┌──────────────┐
│   AMI       │    │  Routes to   │
│  Events     │    │   Agent      │
└──────┬──────┘    │  (Microsip)  │
       │          └──────────────┘
       │
       ▼
┌─────────────────────────┐
│  AMI Listener Service   │
│  (ami_listener.py)      │
│  - Monitors AMI events  │
│  - Extracts caller ID   │
│  - Maps agent extension │
└──────┬──────────────────┘
       │
       ├──────────────────┐
       │                  │
       ▼                  ▼
┌──────────────┐   ┌──────────────┐
│  Dolibarr    │   │  Agent       │
│  API Client  │   │  Listener    │
│              │   │  (HTTP)      │
└──────┬───────┘   └──────┬───────┘
       │                  │
       │                  │
       ▼                  ▼
┌──────────────┐   ┌──────────────┐
│  Search      │   │  Open        │
│  Customer    │   │  Browser     │
│  by Phone    │   │  on Agent    │
└──────────────┘   └──────────────┘
```

## Data Flow

1. **Call Arrival**
   - External caller dials FreePBX
   - FreePBX routes call to first available agent (Microsip)
   - FreePBX generates AMI events (BridgeEnter, Newchannel)

2. **Event Detection**
   - AMI Listener Service connects to FreePBX AMI
   - Listens for call events in real-time
   - Extracts:
     - Caller ID (phone number)
     - Agent extension (from SIP channel)

3. **Customer Lookup**
   - Normalizes phone number (removes formatting)
   - Queries Dolibarr REST API
   - Searches customers by phone/mobile/fax fields
   - Returns customer ID if found

4. **Browser Opening**
   - Determines URL:
     - Customer page if found
     - New customer page if not found
   - Sends HTTP request to agent's machine
   - Agent listener opens browser with URL

## Components

### 1. AMI Listener Service (`ami_listener.py`)

**Purpose**: Monitor FreePBX call events and coordinate customer lookup

**Responsibilities**:
- Connect to FreePBX AMI
- Listen for call routing events
- Extract caller ID and agent extension
- Query Dolibarr API
- Send browser open requests to agents

**Dependencies**:
- `pyst2` library (or use `ami_listener_socket.py` for raw socket)
- `dolibarr_client.py`
- `requests` library

**Configuration**:
- AMI connection settings
- Agent extension mappings
- Dolibarr API settings

### 2. Dolibarr API Client (`dolibarr_client.py`)

**Purpose**: Interface with Dolibarr REST API

**Responsibilities**:
- Authenticate with Dolibarr API
- Search customers by phone number
- Normalize phone numbers for matching
- Generate customer page URLs

**Key Methods**:
- `search_customer_by_phone()`: Search for customer
- `normalize_phone()`: Remove formatting from phone numbers
- `get_customer_url()`: Generate customer page URL
- `get_new_customer_url()`: Generate new customer page URL

### 3. Agent Listener (`agent_listener.py`)

**Purpose**: Lightweight HTTP server on agent machines to receive browser open requests

**Responsibilities**:
- Listen on HTTP port (default 8080)
- Receive browser open requests
- Open browser with specified URL
- Provide health check endpoint

**Endpoints**:
- `GET /open?url=<encoded_url>`: Open browser with URL
- `POST /open` with JSON body: Open browser with URL
- `GET /health`: Health check

### 4. Alternative AMI Listener (`ami_listener_socket.py`)

**Purpose**: Alternative implementation using raw socket connections (no pyst2 dependency)

**Use Case**: When `pyst2` library is not available or causes issues

**Differences**:
- Uses raw socket instead of pyst2 library
- Implements AMI protocol manually
- Same functionality as `ami_listener.py`

## Configuration

### config.ini Structure

```ini
[ami]
host = FreePBX server IP
port = 5038
username = AMI username
password = AMI password

[dolibarr]
base_url = http://dolibarr-server/api/index.php
api_key = API key

[agents]
# Extension to IP:Port mapping
1001 = 192.168.1.10:8080
1002 = 192.168.1.11:8080

[settings]
normalize_phone = true
api_timeout = 5
log_level = INFO
```

## Event Handling

### AMI Events Monitored

1. **BridgeEnter**: Call is bridged (connected) between caller and agent
   - Contains: CallerID, Channel1, Channel2
   - Used to detect when call is answered

2. **Newchannel**: New channel created (alternative detection method)
   - Contains: CallerID, Channel, ChannelState
   - Used as fallback if BridgeEnter is not reliable

### Call Deduplication

- Uses call ID: `{caller_id}_{agent_extension}_{timestamp}`
- Prevents processing same call multiple times
- Cleans up old call records (older than 10 seconds)

## Phone Number Normalization

Phone numbers are normalized to digits only for matching:
- Removes: spaces, dashes, parentheses, plus signs
- Example: `+1 (555) 123-4567` → `15551234567`

This ensures matching works regardless of formatting differences.

## Error Handling

### AMI Connection Failures
- Logs error and exits
- Should be run as service with auto-restart

### Dolibarr API Failures
- Logs error but continues
- Opens new customer page as fallback

### Agent Listener Failures
- Logs warning
- Continues processing (other agents unaffected)

## Scalability Considerations

1. **Multiple Agents**: Each agent runs own listener, no bottleneck
2. **Concurrent Calls**: AMI handles multiple events, deduplication prevents issues
3. **API Rate Limiting**: Dolibarr API calls are sequential per call
4. **Network**: HTTP requests to agents are lightweight

## Security Considerations

1. **AMI Access**: Should be restricted to specific IPs
2. **API Keys**: Stored in config.ini (not in version control)
3. **Agent Listener**: Should be on localhost or use authentication
4. **Network**: Use VPN or secure network for agent communication

## Deployment Options

### Option 1: Centralized Service
- AMI listener runs on FreePBX server or monitoring VM
- Agents run listeners on their machines
- Best for: Centralized management

### Option 2: Distributed
- Each agent machine runs both AMI listener and agent listener
- Requires AMI access from each agent machine
- Best for: Decentralized setup

## Monitoring and Logging

- All components log to console and file (`ami_listener.log`)
- Log levels: DEBUG, INFO, WARNING, ERROR
- Health check endpoint on agent listener
- Test script (`test_connection.py`) for diagnostics

