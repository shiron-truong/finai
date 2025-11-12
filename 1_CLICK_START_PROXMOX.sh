#!/usr/bin/env bash
set -euo pipefail

# Usage:
#   chmod +x 1_CLICK_START_PROXMOX.sh
#   ./1_CLICK_START_PROXMOX.sh /path/to/Balance-Full.ovf 999 local-lvm
#
# Then access: https://<PROXMOX_NODE_IP>:3000

usage() {
  cat <<EOF
Balance Proxmox Import Script
Usage: $0 [OVF_PATH] [VMID] [STORAGE]

Defaults:
  OVF_PATH = proxmox-ova/Balance-Full.ovf
  VMID     = 999
  STORAGE  = local-lvm

Example:
  $0 proxmox-ova/Balance-Full.ovf 501 local-lvm
EOF
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  usage
  exit 0
fi

OVF_PATH="${1:-proxmox-ova/Balance-Full.ovf}"
VMID="${2:-999}"
STORAGE="${3:-local-lvm}"

if [ ! -f "$OVF_PATH" ]; then
  echo "[ERROR] OVF file not found at $OVF_PATH"
  exit 1
fi

echo "[INFO] Importing OVA/OVF to Proxmox..."
qm importovf "$VMID" "$OVF_PATH" "$STORAGE"

echo "[INFO] Applying recommended VM settings..."
qm set "$VMID" --cores 4 --memory 8192 --onboot 1 --tablet 0 --agent enabled=1
qm set "$VMID" --net0 virtio,bridge=vmbr0

echo "[INFO] Starting VM $VMID ..."
qm start "$VMID"
echo "[INFO] VM started. Use 'qm monitor $VMID' or the Proxmox UI to find the assigned IP."
echo "[INFO] Access frontend at: https://<VM_IP>:3000"


