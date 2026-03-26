FROM python:3.11-slim

LABEL maintainer="Security Research Lab"
LABEL description="ViewStateMac 未啟用漏洞展示環境（研究/教學用途）"

WORKDIR /app

# 安裝依賴
RUN pip install flask==3.0.0 --no-cache-dir

# 複製應用程式
COPY app/app.py .
COPY app/attack.py .

# 建立非 root 使用者執行（安全建議）
RUN useradd -m -u 1001 appuser && chown -R appuser /app
USER appuser

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=5s --start-period=3s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/')" || exit 1

CMD ["python", "app.py"]
