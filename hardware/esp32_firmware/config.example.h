#pragma once

// Copy this file to config.h and fill in your local network details.
// config.h is gitignored so Wi-Fi credentials are never committed.

#define WIFI_SSID "YOUR_WIFI_SSID"
#define WIFI_PASSWORD "YOUR_WIFI_PASSWORD"

// Point to the FastAPI telemetry endpoint (port 8000) or standalone wifi_collector.py (port 8765)
#define COLLECTOR_URL "http://192.168.1.100:8000/api/telemetry/ingest"
