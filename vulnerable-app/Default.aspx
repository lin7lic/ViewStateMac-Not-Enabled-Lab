<%@ Page Language="C#" AutoEventWireup="true" CodeBehind="Default.aspx.cs" Inherits="VulnerableApp.Default" EnableViewStateMac="false" %>
<!DOCTYPE html>
<html>
<head runat="server">
    <title>ViewStateMac 漏洞展示 - 易受攻擊版本</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background: #fff0f0; }
        .warning { background: #ff4444; color: white; padding: 10px; border-radius: 5px; margin-bottom: 20px; }
        .container { max-width: 700px; margin: auto; }
        .panel { background: white; border: 1px solid #ccc; padding: 20px; border-radius: 5px; margin-top: 20px; }
        input[type=text] { width: 300px; padding: 5px; }
        input[type=submit] { padding: 8px 20px; background: #cc0000; color: white; border: none; cursor: pointer; border-radius: 3px; }
        .viewstate-box { background: #f5f5f5; padding: 10px; word-break: break-all; font-size: 12px; margin-top: 10px; }
        .label { font-weight: bold; color: #333; }
    </style>
</head>
<body>
    <form id="form1" runat="server">
    <div class="container">
        <div class="warning">
            ⚠️ 警告：此頁面 EnableViewStateMac="false" — 易受 ViewState 竄改攻擊！
        </div>
        <h2>使用者帳號查詢</h2>
        <div class="panel">
            <asp:Label ID="lblMessage" runat="server" Text="請輸入使用者名稱查詢角色：" /><br /><br />
            <asp:TextBox ID="txtUsername" runat="server" />&nbsp;
            <asp:Button ID="btnQuery" runat="server" Text="查詢" OnClick="btnQuery_Click" /><br /><br />
            <asp:Label ID="lblResult" runat="server" ForeColor="Blue" /><br />
            <asp:Label ID="lblRole" runat="server" ForeColor="Green" /><br />
            <asp:Label ID="lblHidden" runat="server" ForeColor="Red" />
        </div>
        <div class="panel">
            <p class="label">目前 ViewState 值（Base64）：</p>
            <div class="viewstate-box" id="vsDisplay">載入中...</div>
        </div>
    </div>
    </form>
    <script>
        var vs = document.querySelector('input[name="__VIEWSTATE"]');
        if (vs) document.getElementById('vsDisplay').innerText = vs.value;
    </script>
</body>
</html>
