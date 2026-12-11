"""Edge Unit agent: runs on the Raspberry Pi beside the inverter.

Reads the inverter (and the Tier 2 meter) every minute over Modbus, read-only.
Keeps readings in a local SQLite queue for up to 7 days when the internet drops.
Uploads them to the API's POST /ingest. Writes a health file for the technician app.

It never writes to an inverter: the Modbus wrapper only exposes read functions.
"""

__version__ = "0.1.0"
