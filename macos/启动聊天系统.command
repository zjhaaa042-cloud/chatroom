#!/bin/bash
# 局域网即时聊天系统 - macOS 启动菜单
# 双击即可运行

cd "$(dirname "$0")/../../src/chatapp"

echo ""
echo "  ╔══════════════════════════════════════════╗"
echo "  ║     局域网即时聊天系统 v1.0              ║"
echo "  ╠══════════════════════════════════════════╣"
echo "  ║  1. 启动服务器                          ║"
echo "  ║  2. 启动客户端（图形界面）              ║"
echo "  ║  3. 同时启动（测试用）                  ║"
echo "  ║  0. 退出                                ║"
echo "  ╚══════════════════════════════════════════╝"
echo ""
read -p "请输入选项 (0-3): " choice

case $choice in
    1)
        echo "正在启动服务器..."
        python3 server.py
        ;;
    2)
        echo "正在启动客户端..."
        python3 client.py &
        ;;
    3)
        echo "正在启动服务器..."
        python3 server.py &
        sleep 2
        echo "正在启动客户端..."
        python3 client.py &
        ;;
    0)
        echo "再见！"
        exit 0
        ;;
    *)
        echo "无效选项"
        ;;
esac

read -p "按 Enter 退出..."
