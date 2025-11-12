# Hướng Dẫn Push Code Lên GitHub

## Bước 1: Tạo Repository Trên GitHub

1. Truy cập: https://github.com/new
2. Điền thông tin:
   - **Repository name**: `balance-bloomberg-vietnam-2025` (hoặc tên bạn muốn)
   - **Description**: `Balance - Bloomberg Asia Vietnam 2025 - Professional Financial News Platform`
   - **Visibility**: Chọn Public hoặc Private
   - **KHÔNG** tích vào "Initialize this repository with a README" (vì đã có code local)
3. Click **Create repository**

## Bước 2: Kết Nối Local Repository Với GitHub

Sau khi tạo repository, GitHub sẽ hiển thị các lệnh. Chạy các lệnh sau:

```bash
# Thêm remote origin (thay YOUR_REPO_NAME bằng tên repository bạn vừa tạo)
git remote add origin https://github.com/shiron-truong/YOUR_REPO_NAME.git

# Đổi tên branch thành main (nếu đang dùng master)
git branch -M main

# Push code lên GitHub
git push -u origin main
```

## Hoặc Sử Dụng SSH (Nếu đã setup SSH key)

```bash
git remote add origin git@github.com:shiron-truong/YOUR_REPO_NAME.git
git branch -M main
git push -u origin main
```

## Bước 3: Xác Thực

Nếu sử dụng HTTPS, GitHub sẽ yêu cầu:
- **Username**: shiron-truong
- **Password**: Sử dụng Personal Access Token (không phải password GitHub)

### Tạo Personal Access Token:

1. Vào: https://github.com/settings/tokens
2. Click **Generate new token** → **Generate new token (classic)**
3. Đặt tên token (ví dụ: "balance-project")
4. Chọn scope: **repo** (full control)
5. Click **Generate token**
6. Copy token và dùng làm password khi push

## Lệnh Nhanh (Sau Khi Tạo Repository)

```bash
# Thay YOUR_REPO_NAME bằng tên repository thực tế
git remote add origin https://github.com/shiron-truong/YOUR_REPO_NAME.git
git branch -M main
git push -u origin main
```

## Kiểm Tra

Sau khi push thành công, truy cập:
https://github.com/shiron-truong/YOUR_REPO_NAME

## Các Lệnh Git Hữu Ích

```bash
# Xem trạng thái
git status

# Xem remote
git remote -v

# Thêm file mới
git add .
git commit -m "Your commit message"
git push

# Xem lịch sử commit
git log --oneline
```

