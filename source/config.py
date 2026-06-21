"""
统一聊天系统 - 配置模块
Telegram 风格主题
"""

import os
import sys

# ==================== 平台检测 ====================
IS_MAC = sys.platform == 'darwin'
IS_WIN = sys.platform == 'win32'
IS_LINUX = sys.platform.startswith('linux')

# ==================== 跨平台字体 ====================
if IS_MAC:
    FONT = 'SF Pro Text'
elif IS_WIN:
    FONT = 'Segoe UI'
else:
    FONT = 'DejaVu Sans'

# ==================== 服务器配置 ====================
SERVER_HOST = '0.0.0.0'
SERVER_PORT = 9999
MAX_CONNECTIONS = 50
BUFFER_SIZE = 65536

# ==================== 客户端配置 ====================
DEFAULT_SERVER_IP = '127.0.0.1'
DEFAULT_SERVER_PORT = 9999

# ==================== 文件传输配置 ====================
DOWNLOAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'downloads')
MAX_FILE_SIZE = 100 * 1024 * 1024

# ==================== Telegram 风格主题 ====================
THEME = {
    # 主背景
    'bg_main': '#0f0f0f',
    'bg_chat': '#17212b',         # Telegram 聊天区深蓝黑
    'bg_sidebar': '#1a1a2e',
    'bg_input_bar': '#1c2a3a',

    # 气泡
    'bubble_self': '#2b5278',     # 自己消息：Telegram 蓝
    'bubble_other': '#182533',    # 他人消息：深色气泡
    'bubble_system': '#1a2a3a',

    # 文字
    'text_primary': '#ffffff',
    'text_secondary': '#aab2bd',
    'text_self': '#ffffff',
    'text_other': '#ffffff',

    # 标签色
    'accent': '#2ea6ff',          # Telegram 蓝
    'accent_hover': '#3cb4ff',
    'green': '#4caf50',
    'red': '#ef5350',
    'orange': '#ff9800',
    'purple': '#ab47bc',
    'yellow': '#ffd54f',
    'cyan': '#26c6da',

    # 系统消息色
    'color_system': '#6c7883',
    'color_private': '#ab47bc',
    'color_room': '#4caf50',
    'color_self': '#2ea6ff',
    'color_file': '#ff9800',
    'color_error': '#ef5350',

    # 输入区
    'input_bg': '#1c2a3a',
    'input_fg': '#e9e9e9',
    'input_border': '#2d4154',

    # 字体
    'font': FONT,
    'font_size': 12,
    'font_small': 10,

    # 圆角
    'radius': 8,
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
