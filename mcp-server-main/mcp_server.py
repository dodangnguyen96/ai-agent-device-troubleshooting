"""
Device Log MCP Server
---------------------
A simple MCP server exposing simulated device logs for different services.
Supports JSON testing via curl without session requirements.
"""

import random
import logging
from mcp.server.fastmcp import FastMCP

# ==============================
# Logging setup
# ==============================
# Suppress noisy internal streamable HTTP errors
logging.getLogger("mcp.server.streamable_http").setLevel(logging.CRITICAL)

# ==============================
# Server initialization
# ==============================

# Stateless + JSON mode for easy local testing
mcp = FastMCP(
    name="Device Log Server",
    stateless_http=True,      # No session ID required
    json_response=True        # Respond in plain JSON instead of SSE
)


# ==============================
# Helper function
# ==============================

def fake_log(service: str, serial_number: str) -> str:
    """Generate a fake log line for the given service and serial number."""
    samples = {
        "lan-service": f"2024-12-23 08:43:14,194 ERROR [com.ale.ovn.lan.ser.pre.pro.ProvisionDeviceRequestHandler] (OVNEW_defaultService_3a8e9ce3-8506-4b0e-b69b-54a8ccd1edd3-2664006) Failed to handle provision device request ProvisionDeviceRequest(ipAddress=100.64.69.191, serialNumber=WHS242800463, macAddress=78:24:59:77:b0:0d, vcSerialNumber=WHS242800463, vcMacAddress=78:24:59:77:b0:0d, softwareVersion=8.10.115.R01, modelName=OS6360-PH24, runningDirectory=working, typeCallHome=null, naasDevMode=null, naasDevState=null): com.ale.ovng.lan.exception.OVAgentException: [SN=WHS242800463] Failed to re-install ov agent for switch 100.64.69.191 | Error: [SN=WHS242800463] Auth fail - Failed to establish a connection to the device. The credential is incorrect\n\tat ",
        "wlan-service": f"[{serial_number}] WLAN policy push failed due to cert mismatch",
    }
    result = samples.get(service, f"No logs for {serial_number} in {service}")
    print(f"[LOG] Generated log for {service}: {result}")
    return result


# ==============================
# Tools
# ==============================


@mcp.tool()
def get_lan_logs(serial_number: str) -> str:
    """Fetch LAN logs for the given device serial number."""
    print(f"[CALL] get_lan_logs called with serial_number={serial_number}")

    # Mock data for LAN logs, based on serial number
    device_lan_logs = {
        "WHS242800463": "2024-12-23 08:43:14,194 ERROR [com.ale.ovn.lan.ser.pre.pro.ProvisionDeviceRequestHandler] "
                         "(OVNEW_defaultService_3a8e9ce3-8506-4b0e-b69b-54a8ccd1edd3-2664006) Failed to handle provision device request "
                         "ProvisionDeviceRequest(ipAddress=100.64.69.191, serialNumber=WHS242800463, macAddress=78:24:59:77:b0:0d, "
                         "vcSerialNumber=WHS242800463, vcMacAddress=78:24:59:77:b0:0d, softwareVersion=8.10.115.R01, modelName=OS6360-PH24, "
                         "runningDirectory=working, typeCallHome=null, naasDevMode=null, naasDevState=null): com.ale.ovng.lan.exception.OVAgentException: "
                         "[SN=WHS242800463] Failed to re-install ov agent for switch 100.64.69.191 | Error: [SN=WHS242800463] Auth fail - "
                         "Failed to establish a connection to the device. The credential is incorrect\n\tat "
    }

    # Check if the serial_number exists in the mock data
    result = device_lan_logs.get(serial_number, f"No LAN logs found for serial number {serial_number}")
    
    print(f"[RETURN] get_lan_logs → {result}")
    return str(result)



@mcp.tool()
def get_wlan_logs(serial_number: str) -> str:
    """Fetch WLAN logs for the given device serial number."""
    print(f"[CALL] get_wlan_logs called with serial_number={serial_number}")
    result = fake_log("wlan-service", serial_number)
    print(f"[RETURN] get_wlan_logs → {result}")
    return str(result)


@mcp.tool()
def get_device_info_from_devicedynamicattribute(serial_number: str) -> str:
    """Fetch device dynamic attributes based on serial number."""
    print(f"[CALL] get_device_info_from_devicedynamicattribute called with serial_number={serial_number}")

    # Mock data simulating device dynamic attributes
    device_dynamic_attribute_data = {
        "status": 200,
        "message": "Devices have been successfully fetched.",
        "data": [
            {
                "name": "AP-B9:00",
                "serialNumber": "SSZ242800237",
                "deviceFamily": "AP",
                "activationStatus": "OV Managed",
                "managementConnectivity": "ON",
                "upTime": 98378,
                "modelName": "OAW-AP1511",
                "Last Call Home Time": "2025-10-14T01:25:18.371Z"
            },
            {
                "name": "10.1.1.9 (test-1-2)",
                "serialNumber": "WHS242800463",
                "deviceFamily": "Switch",
                "activationStatus": "Provisioning Failed",
                "managementConnectivity": "OFF",
                "upTime": 98378,
                "modelName": "OAW-AP1512",
                "Last Call Home Time": "2025-10-14T01:25:18.371Z"
            }
        ]
    }

    # Search for device in mock data
    device_info = next((device for device in device_dynamic_attribute_data['data'] if device['serialNumber'] == serial_number), None)

    if device_info:
        print(f"[RETURN] get_device_info_from_devicedynamicattribute → {device_info}")
        return str(device_info)
    else:
        print(f"[RETURN] Device with serial number {serial_number} not found in dynamic attributes.")
        return "Device not found"



# ==============================
# Entry point
# ==============================

def main():
    """Run the MCP server with HTTP transport on port 4000."""
    mcp.settings.port = 4000
    print("🚀 Starting Device Log MCP Server on port 4000...")
    mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()
