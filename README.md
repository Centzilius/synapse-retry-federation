# Synapse Retry Federation
Use the Synapse Admin API to reconnect federation servers marked as offline in bulk based on when the federation failure occured.

## Why?
After weird network issues (like resolver not responding) Synapse can mark federation servers as offline as it can not contact them. After fixing the cause this tool can be used to accelerate issue resolution.

## Requirements
* Matrix Access Token with Admin privileges
* Exposed Synapse Admin API

## Usage
```bash
synapse-retry-federation --homeserver matrix.example.com --token TOKEN --days 2
```