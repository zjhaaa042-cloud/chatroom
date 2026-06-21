"""
统一聊天系统 - 配置模块
整合所有四个步骤的功能配置
"""

import os
import sys
import platform

# ==================== 平台检测 ====================
IS_MAC = sys.platform == 'darwin'
IS_WIN = sys.platform == 'win32'
IS_LINUX = sys.platform.startswith('linux')

# ==================== 跨平台字体 ====================
if IS_MAC:
    SYSTEM_FONT = 'SF Pro Text'
    CJK_FONT = 'PingFang SC'
elif IS_WIN:
    SYSTEM_FONT = 'Microsoft YaHei'
    CJK_FONT = 'Microsoft YaHei'
else:
    SYSTEM_FONT = 'DejaVu Sans'
    CJK_FONT = 'Noto Sans CJK SC'

# ==================== 服务器配置 ====================
SERVER_HOST = '0.0.0.0'
SERVER_PORT = 9999
MAX_CONNECTIONS = 50
BUFFER_SIZE = 65536  # 64KB

# ==================== 客户端配置 ====================
DEFAULT_SERVER_IP = '127.0.0.1'
DEFAULT_SERVER_PORT = 9999

# ==================== 文件传输配置 ====================
DOWNLOAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'downloads')
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB

# ==================== 主题配置 ====================
THEME = {
    'bg_dark': '#1e1e1e',
    'bg_input': '#2d2d2d',
    'fg_primary': '#d4d4d4',
    'fg_system': '#569cd6',
    'fg_private': '#ce9178',
    'fg_room': '#6a9955',
    'fg_self': '#4ec9b0',
    'fg_file': '#c586c0',
    'fg_error': '#f44747',
    'font_family': SYSTEM_FONT,
    'font_size': 10,
}

# ==================== 表情包 ====================
EMOJI_LIST = [
    '😀', '😂', '😍', '🤔', '😎', '😢', '😡', '👍',
    '❤️', '🎉', '🔥', '💯', '😊', '🙏', '💪', '🌟',
    '🐱', '🐶', '🌸', '🍕', '🎮', '💻', '📚', '☕',
]

# ==================== 命令帮助文本 ====================
HELP_TEXT = """
╔══════════════════════════════════════════════╗
║         局域网即时聊天系统 - 命令帮助         ║
╠══════════════════════════════════════════════╣
║  直接在输入框打字      公共频道发言           ║
║  /pm <用户名> <消息>   发送私聊消息           ║
║  /create <房间名>      创建一个聊天室         ║
║  /join <房间名>        加入已有聊天室         ║
║  /leave                退出当前聊天室         ║
║  /room <消息>          在聊天室内发言         ║
║  /list                 查看在线用户和聊天室   ║
║  /help                 显示本帮助             ║
║  /quit                 退出聊天               ║
╠══════════════════════════════════════════════╣
║  工具栏功能:                                  ║
║  😀 表情    -   快捷发送表情符号              ║
║  📁 发文件  -   选择文件发送给指定用户        ║
║  👥 在线    -   刷新在线用户列表              ║
║  ❓ 帮助    -   显示命令帮助                  ║
║  🗑 清屏    -   清除聊天记录                  ║
╚══════════════════════════════════════════════╝
"""
