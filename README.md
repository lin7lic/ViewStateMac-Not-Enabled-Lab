# ViewStateMac Not Enabled — 漏洞展示環境

> ⚠️ 本專案僅供資安研究、教學與 CTF 練習使用，請勿用於未授權系統。

模擬 ASP.NET WebForms 應用程式在 `EnableViewStateMac="false"` 設定下，攻擊者如何竄改 ViewState 繞過授權機制的完整展示環境。

---

## 漏洞說明

| 項目 | 說明 |
|------|------|
| **漏洞名稱** | ViewStateMac is Not Enabled |
| **影響平台** | ASP.NET WebForms |
| **漏洞設定** | `enableViewStateMac="false"` |
| **攻擊效果** | 繞過授權、竄改伺服器端狀態、越權存取 |

ASP.NET ViewState 預設會用 HMAC（ViewStateMac）驗證資料完整性。當開發者關閉此驗證，攻擊者只需 Base64 解碼 → 修改內容 → 重新編碼，即可在不被偵測的情況下竄改任意 ViewState 值。

---

## 環境需求

- Docker（不需要 buildx，相容舊版）
- Linux / macOS / WSL

---

## 快速啟動

```bash
# 1. Clone 專案
git clone https://github.com/lin7lic/ViewStateMac-Not-Enabled-Lab
cd ViewStateMac-Not-Enabled-Lab

# 2. 賦予執行權限
chmod +x start.sh

# 3. 啟動易受攻擊的應用程式
./start.sh

# 4. 開啟瀏覽器
http://localhost:5000
```

---

## 執行攻擊展示

```bash
docker run --rm --network lab-network \
  -v $(pwd)/app/attack.py:/attack.py \
  -e TARGET_URL=http://viewstate-vulnerable:5000/ \
  python:3.11-slim \
  sh -c 'pip install requests -q && python /attack.py'
```

成功後會看到：

```
[+] 成功在 ViewState 中找到 'guest' 並替換為 'administrator'
[+] 🎯 攻擊成功！伺服器接受了竄改的 ViewState！
[+] 取得機密資料: FLAG{viewstate_mac_bypass_success}
```

---

## 攻擊原理

```
正常流程：
  瀏覽器 → ViewState: eyJ...（UserRole: guest） → 伺服器信任

攻擊流程：
  1. 取得 __VIEWSTATE Base64 值
  2. Base64 解碼 → {"UserRole": "guest"}
  3. 修改 → {"UserRole": "administrator"}
  4. Base64 重新編碼
  5. 提交竄改表單 → 伺服器無驗證，直接信任 ✅
```

頁面上也有「⚡ 發動攻擊」按鈕，可在瀏覽器直接觸發。

---

## 目錄結構

```
ViewStateMac-Not-Enabled-Lab/
├── Dockerfile                  # Linux 容器（Python/Flask）
├── docker-compose.yml          # 完整環境編排
├── start.sh                    # 一鍵啟動腳本（不需要 buildx）
├── app/
│   ├── app.py                  # ⚠️ 易受攻擊的 Web 應用程式
│   └── attack.py               # 攻擊展示腳本
├── vulnerable-app/             # 真實 ASP.NET 原始碼（參考）
│   ├── Default.aspx
│   ├── Default.aspx.cs
│   └── Web.config
└── README.md
```

---

## 修補方式

### ASP.NET web.config

```xml
<system.web>
  <!-- 方法 1：啟用 MAC 驗證（最低要求） -->
  <pages enableViewStateMac="true" />

  <!-- 方法 2：加密 ViewState（更安全） -->
  <pages viewStateEncryptionMode="Always" />

  <!-- 方法 3：固定 MachineKey（多伺服器環境必做） -->
  <machineKey
    validationKey="[64位元Hex]"
    decryptionKey="[48位元Hex]"
    validation="HMACSHA256" />
</system.web>
```

### 根本解法：授權資訊移至伺服器端

```csharp
// ❌ 錯誤：信任 ViewState 中的角色
string role = ViewState["UserRole"]?.ToString();

// ✅ 正確：從伺服器端 Session 或資料庫取得
string role = Session["UserRole"]?.ToString()
           ?? GetRoleFromDatabase(userId);
```

---

## 停止環境

```bash
docker rm -f viewstate-vulnerable
docker network rm lab-network
```

---

## License

MIT — 僅供教學研究用途
