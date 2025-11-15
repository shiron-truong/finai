# Hướng Dẫn Cấu Hình Git trong Cursor

## Cách 1: Sử dụng Source Control Panel trong Cursor

### Bước 1: Mở Source Control
1. Click vào biểu tượng **Source Control** (nhánh cây) ở sidebar bên trái
2. Hoặc nhấn `Ctrl+Shift+G` (Windows/Linux) hoặc `Cmd+Shift+G` (Mac)

### Bước 2: Kiểm tra Remote
1. Ở Source Control panel, click vào **...** (3 chấm) ở trên cùng
2. Chọn **Remote** → **Show Remote**
3. Kiểm tra xem đã có `origin` chưa

Nếu chưa có, thêm remote:
1. Click **...** → **Remote** → **Add Remote**
2. Name: `origin`
3. URL: `https://github.com/shiron-truong/finai.git`

### Bước 3: Push Code
1. Ở Source Control panel, bạn sẽ thấy các file đã thay đổi
2. Nhập commit message ở ô trên cùng
3. Click **✓ Commit** (hoặc `Ctrl+Enter`)
4. Click **...** → **Push** → **Push to...** → chọn `origin/main`

## Cách 2: Sử dụng Command Palette

1. Nhấn `Ctrl+Shift+P` (Windows/Linux) hoặc `Cmd+Shift+P` (Mac)
2. Gõ: `Git: Push`
3. Chọn branch `main` và remote `origin`

## Cách 3: Cấu Hình Git Credentials trong Cursor

### Windows - Sử dụng Git Credential Manager

Cursor sẽ tự động sử dụng Git Credential Manager của Windows.

**Lần đầu push:**
1. Khi push, Cursor sẽ mở Windows Credential Manager
2. Nhập:
   - **Username**: `shiron-truong`
   - **Password**: Personal Access Token (từ GitHub)

**Lưu credentials:**
- Windows sẽ tự động lưu credentials
- Lần sau không cần nhập lại

### Cấu hình Personal Access Token

1. Tạo token tại: https://github.com/settings/tokens
2. Click **Generate new token** → **Generate new token (classic)**
3. Đặt tên: `cursor-finai`
4. Chọn scope: **repo** (full control)
5. Click **Generate token**
6. **Copy token ngay** (chỉ hiển thị 1 lần)

### Sử dụng token khi push

Khi Cursor hỏi password:
- **Username**: `shiron-truong`
- **Password**: Dán token vừa copy (không phải mật khẩu GitHub)

## Cách 4: Sử dụng SSH (Khuyến nghị cho bảo mật)

### Tạo SSH Key (nếu chưa có)

1. Mở terminal trong Cursor: `Ctrl+`` (backtick)
2. Chạy lệnh:
```bash
ssh-keygen -t ed25519 -C "shiron.truong@gmail.com"
```
3. Nhấn Enter để chấp nhận đường dẫn mặc định
4. Nhập passphrase (hoặc Enter để bỏ qua)

### Thêm SSH Key vào GitHub

1. Copy public key:
```bash
cat ~/.ssh/id_ed25519.pub
```
Hoặc trên Windows:
```powershell
type $env:USERPROFILE\.ssh\id_ed25519.pub
```

2. Truy cập: https://github.com/settings/keys
3. Click **New SSH key**
4. Title: `Cursor - Finai Project`
5. Key: Dán nội dung public key
6. Click **Add SSH key**

### Đổi Remote sang SSH

Trong terminal của Cursor:
```bash
git remote set-url origin git@github.com:shiron-truong/finai.git
```

Sau đó push bình thường, không cần nhập password.

## Cách 5: Cấu hình Git Config trong Cursor

### Mở Terminal trong Cursor
- Nhấn `Ctrl+`` (backtick) hoặc `View` → `Terminal`

### Cấu hình Git (nếu chưa có)
```bash
git config --global user.name "shiron-truong"
git config --global user.email "shiron.truong@gmail.com"
```

### Kiểm tra cấu hình
```bash
git config --list
```

## Workflow Thông Thường trong Cursor

### 1. Xem thay đổi
- Mở Source Control panel (`Ctrl+Shift+G`)
- Xem các file đã thay đổi (màu xanh = mới, màu vàng = sửa)

### 2. Stage files
- Click **+** bên cạnh file để stage
- Hoặc click **+** ở "Changes" để stage tất cả

### 3. Commit
- Nhập commit message ở ô trên cùng
- Click **✓ Commit** hoặc `Ctrl+Enter`

### 4. Push
- Click **...** → **Push**
- Hoặc `Ctrl+Shift+P` → `Git: Push`

## Troubleshooting

### Lỗi: "Authentication failed"

**Giải pháp:**
1. Xóa credentials cũ:
   - Windows: Control Panel → Credential Manager → Windows Credentials
   - Tìm `git:https://github.com` và xóa
2. Push lại và nhập token mới

### Lỗi: "Permission denied"

**Giải pháp:**
1. Kiểm tra token có quyền `repo`
2. Tạo token mới nếu cần

### Lỗi: "Remote origin already exists"

**Giải pháp:**
```bash
git remote remove origin
git remote add origin https://github.com/shiron-truong/finai.git
```

### Không thấy Source Control panel

**Giải pháp:**
1. `View` → `Source Control`
2. Hoặc `Ctrl+Shift+G`

## Tips & Tricks

### 1. Xem Git History
- Click vào file → Click **Open Timeline** (icon đồng hồ)
- Hoặc `Ctrl+Shift+P` → `Git: View History`

### 2. So sánh thay đổi
- Click vào file trong Source Control
- Xem diff ở panel bên phải

### 3. Revert changes
- Click **...** bên cạnh file → **Discard Changes**

### 4. Branch management
- Click vào tên branch ở dưới cùng bên trái
- Tạo branch mới, switch branch, merge, etc.

### 5. Git Graph Extension
- Cài extension "Git Graph" trong Cursor
- Xem visual git history

## Tóm Tắt Nhanh

1. **Mở Source Control**: `Ctrl+Shift+G`
2. **Stage files**: Click **+**
3. **Commit**: Nhập message → Click **✓**
4. **Push**: Click **...** → **Push**
5. **Nhập credentials**: Username + Personal Access Token

---

**Lưu ý:** Lần đầu push sẽ cần nhập credentials. Sau đó Windows sẽ lưu và tự động sử dụng.

