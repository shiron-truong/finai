## Balance Proxmox Deployment

### 1. Chuẩn bị
- Copy `Balance-Full.ovf`, `Balance-Full-disk001.vmdk`, `Balance-Full.mf` vào node Proxmox (ví dụ: `/var/lib/vz/template/ova/`).
- Đảm bảo node có:
  - CPU 4 vCPU
  - RAM ≥ 8GB
  - 80GB storage trống
  - Kết nối internet để cập nhật dữ liệu khi cần

### 2. Import nhanh (1 dòng)
```bash
chmod +x 1_CLICK_START_PROXMOX.sh
./1_CLICK_START_PROXMOX.sh proxmox-ova/Balance-Full.ovf 999 local-lvm
```
- Thay `999` bằng VMID mong muốn.
- Thay `local-lvm` bằng storage chứa disk (VD: `local-zfs`).

### 3. Import thủ công
```bash
qm importovf 999 proxmox-ova/Balance-Full.ovf local-lvm
qm set 999 --cores 4 --memory 8192 --onboot 1 --agent enabled=1
qm set 999 --net0 virtio,bridge=vmbr0
qm start 999
```

### 4. Sau khi khởi động
- Vào Proxmox UI → chọn VM → Summary → copy địa chỉ IP.
- Mở `https://IP:3000` (frontend) và `https://IP:8080` (Superdesk CMS).
- Credentials mặc định: `admin@balance.vn / Balance2025!`
- PWA: click install trên trình duyệt để pin app.

### 5. Snapshot & cập nhật
- Snapshot VM sau lần import đầu tiên.
- Để cập nhật dữ liệu thủ công: SSH vào VM → chạy `/opt/balance/tools/run_first_time_import.sh`.



