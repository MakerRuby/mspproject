import subprocess
import time
import httpx
import pytest
import sys
from pathlib import Path


@pytest.mark.integration
def test_launcher_starts_server():
    """启动器能成功拉起后端，/healthz 在 10 秒内返回 200。"""
    # 获取测试文件所在目录的父目录作为项目根目录
    project_root = Path(__file__).parent.parent.absolute()
    proc = subprocess.Popen(
        [sys.executable, "launcher.py", "--no-browser", "--port", "18765"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        cwd=str(project_root)
    )
    try:
        for _ in range(20):
            time.sleep(0.5)
            try:
                res = httpx.get("http://localhost:18765/healthz", timeout=1)
                if res.status_code == 200:
                    return
            except Exception:
                pass
        pytest.fail("Server did not start within 10 seconds")
    finally:
        proc.terminate()
        proc.wait()
