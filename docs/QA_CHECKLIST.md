# Balance QA Checklist

## Windows 11 (Docker Desktop)
1. Giải nén `Balance-Full-2025-Nov11.zip` → double-click `1_CLICK_START.bat`.
2. Kiểm tra Docker Desktop pull đủ 5 container + frontend.
3. Browser tự mở `http://localhost:3000` + `http://localhost:8080`.
4. Xác thực:
   - Auto-login trạng thái `Đã đăng nhập`.
   - Infinite scroll tải thêm tin.
   - VN-Index realtime cập nhật mỗi 3s (quan sát ticker).
   - PWA: `Install Balance` xuất hiện, cài thử rồi mở app dạng standalone.
5. Mở Superdesk, login `admin@balance.vn / Balance2025!`, kiểm tra danh sách 12k bài viết.

## macOS (Sonoma, Apple Silicon)
1. `chmod +x 1_CLICK_START.sh` → chạy script.
2. Đảm bảo Docker Desktop chạy (menu bar icon sáng).
3. Xác nhận frontend và backend hoạt động như checklist Windows.
4. kiểm tra `docker compose` logs để đảm bảo scrapers/ingestors chạy thành công.

## Ubuntu 22.04 (Docker Engine)
1. Cài Docker Engine + docker compose plugin (nếu chưa có).
2. Chạy `1_CLICK_START.sh`.
3. Xác nhận:
   - `docker compose ps` hiển thị tất cả services healthy.
   - Port 3000/8080 mở trong firewall.
   - Truy cập UI + thực hiện tìm kiếm (Elastic).

## Proxmox
1. Copy OVA (`Balance-Full.ova`) + script.
2. `./1_CLICK_START_PROXMOX.sh Balance-Full.ovf 501 local-lvm`.
3. Sau khi boot:
   - SSH vào VM (`ubuntu` / `ubuntu`), `docker compose ps`.
   - Truy cập `https://<vm-ip>:3000`.
   - Chạy `tools/run_first_time_import.sh` nếu cần refresh dữ liệu.

## Regression & Smoke
- Search (Elastic) trả kết quả highlight.
- Dark mode toggle lưu trạng thái (localStorage).
- Service worker đăng ký thành công (`chrome://serviceworker-internals`).
- Scraper ghi log và sinh file JSONL trong `data-initial/articles`.
- Price fetcher tạo CSV trong `data-initial/prices`.
- Admin user tồn tại (`mongo` → `db.users.findOne({email: ...})`).

> Ghi chú: QA thực tế chưa thực thi trong môi trường này. Checklist dùng làm script kiểm thử thủ công trước khi đóng gói ZIP/OVA.



