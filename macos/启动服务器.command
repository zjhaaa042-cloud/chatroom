#!/bin/bash
cd "$(dirname "$0")/../../src/chatapp"
echo "============================================"
echo "  局域网即时聊天系统 - 服务器"
echo "  监听端口: 9999"
echo "  按 Ctrl+C 停止"
echo "============================================"
python3 server.py
