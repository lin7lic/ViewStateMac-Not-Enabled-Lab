using System;
using System.Web.UI;

namespace VulnerableApp
{
    public partial class Default : Page
    {
        // 儲存在 ViewState 的角色（可被竄改！）
        public string UserRole
        {
            get { return ViewState["UserRole"] as string ?? "guest"; }
            set { ViewState["UserRole"] = value; }
        }

        protected void Page_Load(object sender, EventArgs e)
        {
            if (!IsPostBack)
            {
                UserRole = "guest";
            }
        }

        protected void btnQuery_Click(object sender, EventArgs e)
        {
            string username = txtUsername.Text.Trim();
            
            // 模擬查詢
            if (username == "admin")
                UserRole = "administrator";
            else if (username == "user1")
                UserRole = "user";
            else
                UserRole = "guest";

            lblResult.Text = $"查詢結果：使用者 '{username}' 已找到";
            lblRole.Text = $"目前角色（來自 ViewState）：{UserRole}";

            // 危險！直接信任 ViewState 中的角色進行授權判斷
            if (UserRole == "administrator")
            {
                lblHidden.Text = "🔓 管理員內容顯示：SECRET_ADMIN_DATA=FLAG{viewstate_mac_bypass_success}";
            }
            else
            {
                lblHidden.Text = "一般使用者，無法存取管理員資料。";
            }
        }
    }
}
