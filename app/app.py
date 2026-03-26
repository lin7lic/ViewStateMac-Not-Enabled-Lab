#!/usr/bin/env python3
"""
ViewStateMac 漏洞展示 Web 應用程式（Python/Flask 模擬 ASP.NET 行為）
模擬 ASP.NET ViewState 未啟用 MAC 驗證的漏洞情境
"""

from flask import Flask, request, render_template_string, make_response
import base64
import json
import hashlib
import os

app = Flask(__name__)
app.secret_key = os.urandom(24)

# ============================================================
# ViewState 模擬（刻意不加 MAC 驗證 → 漏洞版本）
# ============================================================

def encode_viewstate(data: dict) -> str:
    """將資料序列化並 Base64 編碼（無 MAC → 漏洞）"""
    serialized = json.dumps(data).encode('utf-8')
    return base64.b64encode(serialized).decode('utf-8')

def decode_viewstate(vs_b64: str) -> dict:
    """解碼 ViewState（漏洞版：不驗證 MAC）"""
    try:
        raw = base64.b64decode(vs_b64.encode('utf-8'))
        return json.loads(raw.decode('utf-8'))
    except Exception:
        return {}

# ============================================================
# HTML 模板
# ============================================================

VULNERABLE_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<title>ViewStateMac 漏洞展示</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: 'Segoe UI', Arial, sans-serif; background: #f8f9fa; }
  .header { background: #cc0000; color: white; padding: 15px 30px; }
  .header h1 { font-size: 1.4em; }
  .badge { display: inline-block; background: #ff6600; color: white; 
           font-size: 0.75em; padding: 2px 8px; border-radius: 10px; 
           vertical-align: middle; margin-left: 10px; }
  .container { max-width: 900px; margin: 30px auto; padding: 0 20px; }
  .card { background: white; border: 1px solid #dee2e6; border-radius: 8px; 
          padding: 25px; margin-bottom: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
  .card h2 { font-size: 1.1em; color: #333; margin-bottom: 15px; 
             border-bottom: 2px solid #eee; padding-bottom: 10px; }
  .vuln-banner { background: #fff3cd; border: 1px solid #ffc107; border-radius: 6px;
                 padding: 12px 16px; margin-bottom: 20px; color: #856404; }
  .vuln-banner b { color: #cc0000; }
  input[type=text] { padding: 8px 12px; border: 1px solid #ccc; border-radius: 4px;
                     font-size: 14px; width: 250px; }
  .btn { padding: 9px 20px; background: #0066cc; color: white; border: none;
         border-radius: 4px; cursor: pointer; font-size: 14px; }
  .btn:hover { background: #0052a3; }
  .result-box { margin-top: 15px; padding: 12px; border-radius: 5px; font-size: 14px; }
  .result-info { background: #e8f4fd; border: 1px solid #bee5eb; color: #0c5460; }
  .result-danger { background: #f8d7da; border: 1px solid #f5c6cb; color: #721c24; }
  .result-success { background: #d4edda; border: 1px solid #c3e6cb; color: #155724; }
  .result-warn { background: #fff3cd; border: 1px solid #ffeeba; color: #856404; }
  .flag { font-family: monospace; font-weight: bold; color: #cc0000; font-size: 1.1em; }
  .vs-box { font-family: monospace; font-size: 11px; background: #272822; color: #f8f8f2;
            padding: 15px; border-radius: 5px; word-break: break-all; 
            max-height: 100px; overflow-y: auto; }
  .vs-decoded { font-family: monospace; font-size: 12px; background: #f5f5f5;
                padding: 10px; border-radius: 5px; color: #333; white-space: pre; }
  .steps { counter-reset: step; }
  .step { counter-increment: step; display: flex; gap: 15px; margin-bottom: 12px; 
          align-items: flex-start; }
  .step::before { content: counter(step); min-width: 28px; height: 28px; background: #0066cc;
                  color: white; border-radius: 50%; display: flex; align-items: center;
                  justify-content: center; font-weight: bold; font-size: 13px; flex-shrink: 0; }
  .step-text { padding-top: 4px; font-size: 14px; color: #444; }
  code { background: #f0f0f0; padding: 1px 5px; border-radius: 3px; 
         font-family: monospace; font-size: 12px; }
  .grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
  .label { font-size: 12px; color: #666; margin-bottom: 4px; }
  @media (max-width: 600px) { .grid2 { grid-template-columns: 1fr; } }
  .fix-box { background: #e8f5e9; border: 1px solid #a5d6a7; border-radius: 5px;
             padding: 15px; font-size: 13px; }
  .fix-box code { background: #c8e6c9; color: #1b5e20; display: block; 
                  padding: 8px; margin: 8px 0; border-radius: 4px; font-size: 12px; }
</style>
</head>
<body>
<div class="header">
  <h1>🔓 ViewStateMac 漏洞展示平台 <span class="badge">CVE 研究用途</span></h1>
</div>
<div class="container">

  <div class="vuln-banner">
    ⚠️ <b>漏洞狀態：EnableViewStateMac = false</b> —
    伺服器不驗證 ViewState 完整性，攻擊者可自由竄改其內容。
  </div>

  <!-- 查詢表單 -->
  <div class="card">
    <h2>📋 使用者資料查詢（含 ViewState 角色）</h2>
    <form method="POST" action="/">
      <input type="hidden" name="__VIEWSTATE" value="{{ viewstate }}">
      <div style="display:flex; gap:10px; align-items:center; flex-wrap:wrap;">
        <input type="text" name="username" placeholder="輸入使用者名稱（admin / user1 / guest）"
               value="{{ username }}">
        <button type="submit" class="btn">查詢</button>
      </div>
    </form>

    {% if result %}
    <div class="result-box result-info">
      <b>查詢結果：</b>{{ result }}
    </div>
    <div class="result-box result-warn">
      <b>ViewState 中的角色：</b> {{ role }}
    </div>
    {% if role == 'administrator' %}
    <div class="result-box result-danger">
      🔓 <b>管理員內容已解鎖：</b><br>
      <span class="flag">FLAG{viewstate_mac_bypass_success_no_validation}</span><br>
      <small>機密資料：DB_PASS=s3cr3t | API_KEY=abc123xyz | ADMIN_TOKEN=eyJhbGci...</small>
    </div>
    {% else %}
    <div class="result-box" style="background:#f5f5f5; border:1px solid #ccc; color:#555;">
      🔒 一般使用者，無法存取管理員資料。
    </div>
    {% endif %}
    {% endif %}
  </div>

  <div class="grid2">
    <!-- ViewState 內容 -->
    <div class="card">
      <h2>📦 當前 ViewState 值</h2>
      <div class="label">Base64 編碼（攻擊目標）</div>
      <div class="vs-box">{{ viewstate }}</div>
      <br>
      <div class="label">解碼後內容（JSON）</div>
      <div class="vs-decoded">{{ decoded }}</div>
    </div>

    <!-- 攻擊方法 -->
    <div class="card">
      <h2>⚔️ 攻擊方式</h2>
      <div class="steps">
        <div class="step">
          <div class="step-text">取得頁面，抓取 <code>__VIEWSTATE</code> 隱藏欄位值</div>
        </div>
        <div class="step">
          <div class="step-text">Base64 解碼 → 看到 <code>{"UserRole": "guest"}</code></div>
        </div>
        <div class="step">
          <div class="step-text">修改為 <code>{"UserRole": "administrator"}</code></div>
        </div>
        <div class="step">
          <div class="step-text">Base64 重新編碼，替換表單欄位</div>
        </div>
        <div class="step">
          <div class="step-text">提交表單 → 伺服器無驗證，直接信任 ✅</div>
        </div>
      </div>
      <br>
      <div style="font-size:13px; color:#666;">
        💡 使用下方「攻擊模擬」區塊可直接觸發攻擊
      </div>
    </div>
  </div>

  <!-- 攻擊模擬 -->
  <div class="card">
    <h2>🎯 攻擊模擬（直接竄改 ViewState）</h2>
    <p style="font-size:13px; color:#555; margin-bottom:15px;">
      以下按鈕會自動構造一個包含 <code>administrator</code> 角色的竄改 ViewState 並提交：
    </p>
    <form method="POST" action="/" id="attackForm">
      <input type="hidden" name="__VIEWSTATE" id="maliciousVS" value="">
      <input type="hidden" name="username" value="hacker">
      <button type="button" class="btn" style="background:#cc0000;"
              onclick="launchAttack()">⚡ 發動攻擊（竄改 ViewState → administrator）</button>
    </form>
    <script>
    function launchAttack() {
      // 直接構造惡意 ViewState（無需知道原始值）
      var malicious = JSON.stringify({"UserRole": "administrator", "tampered": true});
      var b64 = btoa(unescape(encodeURIComponent(malicious)));
      document.getElementById('maliciousVS').value = b64;
      document.getElementById('attackForm').submit();
    }
    </script>
  </div>

  <!-- 修補建議 -->
  <div class="card">
    <h2>🛡️ 修補方式</h2>
    <div class="fix-box">
      <b>方法 1：啟用 ViewStateMac（最低要求）</b>
      <code>&lt;pages enableViewStateMac="true" /&gt;</code>
      
      <b>方法 2：啟用 ViewState 加密（更安全）</b>
      <code>&lt;pages viewStateEncryptionMode="Always" /&gt;</code>
      
      <b>方法 3：設定固定 MachineKey（多伺服器環境）</b>
      <code>&lt;machineKey validationKey="[64 hex chars]" 
              decryptionKey="[48 hex chars]"
              validation="HMACSHA256" /&gt;</code>
      
      <b>方法 4：將授權邏輯移至伺服器端 Session，不依賴 ViewState</b>
      <code>Session["UserRole"] = "administrator";  // 儲存在伺服器端</code>
    </div>
  </div>

</div>
</body>
</html>
"""

# ============================================================
# 路由
# ============================================================

@app.route('/', methods=['GET', 'POST'])
def index():
    result = None
    role = 'guest'
    username = ''
    tampered = False

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        vs_b64 = request.form.get('__VIEWSTATE', '')

        # ⚠️ 漏洞：直接信任 ViewState，不驗證 MAC
        state = decode_viewstate(vs_b64)
        
        # 正常業務邏輯：根據帳號設定角色
        if username == 'admin':
            server_role = 'administrator'
        elif username == 'user1':
            server_role = 'user'
        else:
            server_role = 'guest'

        # 取得 ViewState 中的角色（可被竄改！）
        vs_role = state.get('UserRole', 'guest')
        tampered = state.get('tampered', False)
        
        # 漏洞：如果 ViewState 中有角色資訊，直接使用（不驗證來源）
        if vs_role == 'administrator':
            role = 'administrator'
        else:
            role = server_role

        result = f"使用者 '{username}' {'（⚠️ ViewState 已被竄改！）' if tampered else ''} - 伺服器角色: {server_role}"
        
        # 更新 ViewState
        new_state = {'UserRole': role, 'username': username}
    else:
        new_state = {'UserRole': 'guest', 'username': ''}

    viewstate = encode_viewstate(new_state)
    
    import json
    decoded_display = json.dumps(new_state, ensure_ascii=False, indent=2)
    
    return render_template_string(
        VULNERABLE_TEMPLATE,
        viewstate=viewstate,
        decoded=decoded_display,
        result=result,
        role=role,
        username=username
    )

if __name__ == '__main__':
    print("=" * 60)
    print(" ViewStateMac 漏洞展示伺服器（研究用途）")
    print(" 存取: http://localhost:5000")
    print("=" * 60)
    app.run(host='0.0.0.0', port=5000, debug=False)
