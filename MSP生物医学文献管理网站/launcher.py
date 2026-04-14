"""
双击启动入口：拉起 FastAPI 后端子进程，健康检查通过后打开默认浏览器。
命令行参数（供测试使用）：
  --no-browser   不打开浏览器
  --port PORT    指定端口（默认随机可用端口）
"""
import argparse
import socket
import subprocess
import sys
import time
import webbrowser
from pathlib import Path


def find_free_port() -> int:
    with socket.socket() as s:
        s.bind(("", 0))
        return s.getsockname()[1]


def wait_for_server(port: int, timeout: float = 15.0) -> bool:
    import urllib.request
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            urllib.request.urlopen(f"http://localhost:{port}/healthz", timeout=1)
            return True
        except Exception:
            time.sleep(0.3)
    return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--port", type=int, default=0)
    args = parser.parse_args()

    port = args.port if args.port else find_free_port()
    root = Path(__file__).parent

    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.main:app",
         "--host", "127.0.0.1", "--port", str(port)],
        cwd=root,
    )

    print(f"[MSP] 正在启动服务（端口 {port}）…")
    if not wait_for_server(port):
        print("[MSP] 启动超时，请检查日志。")
        proc.terminate()
        sys.exit(1)

    print(f"[MSP] 服务已就绪：http://localhost:{port}")
    if not args.no_browser:
        webbrowser.open(f"http://localhost:{port}")

    try:
        proc.wait()
    except KeyboardInterrupt:
        proc.terminate()


if __name__ == "__main__":
    main()
