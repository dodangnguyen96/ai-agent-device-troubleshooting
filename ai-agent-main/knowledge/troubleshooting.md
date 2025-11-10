# Troubleshooting Knowledge Base

## WLAN Policy Error
- **Symptom:** `[serial] WLAN policy push failed due to cert mismatch`  
- **Root Cause:** Certificate CN mismatch between the access point and the WLAN controller.  
- **Workaround:** Regenerate the WLAN certificate for the AP, update the controller trust store, and redeploy the WLAN policy.

---

## LAN Connection Issues
- **Symptom:** [serial] Auth fail - Failed to establish a connection to the device. The credential is incorrect
- **Root Cause:**  The credential configuration in the Management User Template does not match the credential configuration in the device.
- **Workaround:** Please check and ensure that the credential configuration in the Management User Template is correct (Configure -> Inventory -> CLI-Based Provisioning)