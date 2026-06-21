"""
统一聊天系统 - 启动器
用法:
  python run.py server         启动服务器
  python run.py client         启动客户端（图形界面）
  python run.py                显示此帮助
"""

import sys
import os

# 确保能找到 config 模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    if len(sys.argv) < 2:
        print("""
╔══════════════════════════════════════════════╗
║      局域网即时聊天系统 - 启动器              ║
╠══════════════════════════════════════════════╣
║  python run.py server    启动服务器          ║
║  python run.py client    启动客户端 (GUI)    ║
╚══════════════════════════════════════════════╝
        """)
        return

    mode = sys.argv[1].lower()

    if mode == 'server':
        from server import ChatServer
        server = ChatServer()
        server.start()
    elif mode == 'client':
        from client import ChatClient
        ChatClient().run()
    else:
        print(f"未知模式: {mode}，请使用 server 或 client")


if __name__ == '__main__':
    main()
