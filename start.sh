#!/bin/bash
# ================================================================
# ViewState Lab 啟動腳本
# 解決 buildx 版本不相容問題，改用 docker build 直接建置
# ================================================================

set -e

echo "======================================================"
echo " ViewStateMac 漏洞展示環境 - 啟動腳本"
echo "======================================================"


# 直接用 docker build（不需要 buildx）
echo "[1/2] 建置映像檔..."
docker build -t ViewStateMac-Not-Enabled-Lab-vulnerable-app .

# 建立網路
echo "[2/2] 啟動容器..."
docker network create lab-network 2>/dev/null || true

# 啟動易受攻擊的應用程式
docker run -d \
  --name viewstate-vulnerable \
  --network lab-network \
  -p 5000:5000 \
  --restart unless-stopped \
  ViewStateMac-Not-Enabled-Lab-vulnerable-app

echo ""
echo "======================================================"
echo " ✅ 啟動成功！"
echo " 瀏覽器開啟：http://localhost:5000"
echo "======================================================"
echo ""
echo " 執行攻擊腳本："
echo "   docker run --rm --network lab-network \\"
echo "     -v \$(pwd)/app/attack.py:/attack.py \\"
echo "     -e TARGET_URL=http://viewstate-vulnerable:5000/ \\"
echo "     python:3.11-slim sh -c 'pip install requests -q && python /attack.py'"
echo "======================================================"
