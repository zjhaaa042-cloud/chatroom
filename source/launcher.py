"""
聊天系统 - 图形启动菜单 (Telegram 风格)
双击即可选择启动服务器或客户端
支持 Windows / macOS / Linux
"""

import tkinter as tk
from tkinter import messagebox
import subprocess
import os
import sys
import socket

# 平台检测
IS_MAC = sys.platform == 'darwin'
IS_WIN = sys.platform == 'win32'
IS_FROZEN = getattr(sys, 'frozen', False)

# 定位应用目录
if IS_FROZEN:
    APP_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))

# Telegram 暗色主题
BG = '#17212b'
BG_CARD = '#1c2a3a'
BG_BTN = '#232e3c'
ACCENT = '#2ea6ff'
ACCENT_HOVER = '#3cb4ff'
GREEN = '#4caf50'
ORANGE = '#ff9800'
TEXT = '#e9e9e9'
TEXT_SEC = '#868e96'
HEADER_COLORS = ['#1a3a5c', '#1d3d60', '#204064', '#234368', '#26466c']

# 跨平台字体
if IS_MAC:
    FONT = 'PingFang SC'
elif IS_WIN:
    FONT = 'Segoe UI'
else:
    FONT = 'DejaVu Sans'

# 可执行文件 / 脚本路径
if IS_FROZEN:
    PYTHON_EXE = sys.executable
    SERVER_TARGET = os.path.join(APP_DIR, '聊天服务器.exe')
    CLIENT_TARGET = os.path.join(APP_DIR, '聊天客户端.exe')
else:
    PYTHON_EXE = sys.executable
    SERVER_TARGET = os.path.join(APP_DIR, 'server.py')
    CLIENT_TARGET = os.path.join(APP_DIR, 'client.py')


def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return '127.0.0.1'


class Launcher:
    """Telegram 风格启动菜单"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("TeleChat 启动器")
        self.root.geometry("520x520")
        self.root.resizable(False, False)
        self.root.configure(bg=BG)
        try:
            self.root.attributes('-alpha', 0.98)
        except Exception:
            pass

        self.server_process = None
        self.client_process = None
        self.local_ip = get_local_ip()

        self._build_ui()

    def _gradient_header(self, parent, height=44, text=""):
        c = tk.Canvas(parent, height=height, highlightthickness=0, bg=HEADER_COLORS[0])
        c.pack(fill=tk.X)
        for i, color in enumerate(HEADER_COLORS):
            y = i * (height // 5)
            c.create_rectangle(0, y, 999, y + height // 5 + 1, fill=color, outline='')
        c.create_text(14, height // 2, anchor='w', text=text,
                      fill='white', font=(FONT, 13, 'bold'))
        return c

    def _build_ui(self):
        # 渐变标题栏
        self._gradient_header(self.root, 44, "💬 TeleChat 启动器")

        # 主容器
        main = tk.Frame(self.root, bg=BG)
        main.pack(fill=tk.BOTH, expand=True, padx=20, pady=16)

        # ===== 信息卡片 =====
        card = tk.Frame(main, bg=BG_CARD, padx=16, pady=12)
        card.pack(fill=tk.X, pady=(0, 14))

        tk.Label(card, text="局域网即时聊天系统", font=(FONT, 14, 'bold'),
                 bg=BG_CARD, fg=ACCENT).pack(anchor=tk.W)

        tk.Label(card, text=f"v1.0  |  {'打包版' if IS_FROZEN else '开发版'}",
                 font=(FONT, 9), bg=BG_CARD, fg=TEXT_SEC).pack(anchor=tk.W, pady=(2, 0))

        tk.Label(card, text=f"🖥 本机 IP: {self.local_ip}  |  端口: 9999",
                 font=(FONT, 10), bg=BG_CARD, fg=TEXT).pack(anchor=tk.W, pady=(6, 0))

        # 功能标签
        features_frame = tk.Frame(card, bg=BG_CARD)
        features_frame.pack(anchor=tk.W, pady=(8, 0))
        for tag in ['公共聊天', '私聊', '聊天室', '文件传输', '表情包']:
            lbl = tk.Label(features_frame, text=f"#{tag}",
                           font=(FONT, 8), bg='#25364a', fg=ACCENT,
                           padx=6, pady=2)
            lbl.pack(side=tk.LEFT, padx=2)

        # ===== 提示 =====
        tk.Label(main, text="先在一台电脑启动服务器，再启动客户端连接",
                 font=(FONT, 9), bg=BG, fg=TEXT_SEC).pack(pady=(0, 10))

        # ===== 按钮 =====
        btn_frame = tk.Frame(main, bg=BG)
        btn_frame.pack(fill=tk.X)

        def make_btn(text, cmd, color, hover=''):
            btn = tk.Button(btn_frame, text=text, command=cmd,
                            font=(FONT, 11, 'bold'), anchor='center',
                            bg=color, fg='white', activebackground=hover or color,
                            relief=tk.FLAT, bd=0, height=2,
                            cursor='hand2')
            btn.pack(fill=tk.X, pady=4)
            return btn

        self.btn_server = make_btn(
            '🖥  启动服务器                          ',
            self._start_server, ACCENT, ACCENT_HOVER)

        self.btn_client = make_btn(
            '💬  启动客户端                           ',
            self._start_client, GREEN, '#5cb860')

        self.btn_both = make_btn(
            '🚀  一键启动（服务器 + 客户端）       ',
            self._start_both, ORANGE, '#ffb74d')

        # ===== 状态 =====
        status_frame = tk.Frame(main, bg=BG, height=40)
        status_frame.pack(fill=tk.X, pady=(8, 0))
        status_frame.pack_propagate(False)

        self.lbl_status = tk.Label(
            status_frame, text="就绪 - 请选择启动模式",
            font=(FONT, 9), bg=BG, fg=TEXT_SEC)
        self.lbl_status.pack(side=tk.LEFT)

        # ===== 底部按钮 =====
        bottom = tk.Frame(self.root, bg=BG)
        bottom.pack(fill=tk.X, padx=20, pady=(0, 16))

        tk.Button(bottom, text="❌ 退出", command=self._on_close,
                  font=(FONT, 10), bg=BG_BTN, fg=TEXT_SEC,
                  activebackground='#3a4a5a', activeforeground=TEXT,
                  relief=tk.FLAT, bd=0, padx=20, pady=6,
                  cursor='hand2').pack(side=tk.RIGHT)

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    # ==================== 启动逻辑 ====================

        # 按钮区域
        btn_frame = tk.Frame(self.root, bg='#1e1e1e')
        btn_frame.pack(pady=16)

        btn_kwargs = {
            'font': (FONT, 11, 'bold'),
            'width': 26, 'height': 2,
            'bd': 0, 'cursor': 'hand2'
        }

        # 启动服务器按钮
        self.btn_server = tk.Button(
            btn_frame, text="🖥  启动服务器",
            command=self._start_server,
            bg='#0e639c', fg='white',
            activebackground='#1177bb', activeforeground='white',
            **btn_kwargs
        )
        self.btn_server.pack(pady=5)

        # 启动客户端按钮
        self.btn_client = tk.Button(
            btn_frame, text="💬  启动客户端",
            command=self._start_client,
            bg='#388a34', fg='white',
            activebackground='#4da649', activeforeground='white',
            **btn_kwargs
        )
        self.btn_client.pack(pady=5)

        # 一键测试按钮
        self.btn_both = tk.Button(
            btn_frame, text="🚀  一键启动（服务器+客户端）",
            command=self._start_both,
            bg='#c5610a', fg='white',
            activebackground='#e07f20', activeforeground='white',
            **btn_kwargs
        )
        self.btn_both.pack(pady=5)

        # 状态
        self.lbl_status = tk.Label(
            self.root, text="就绪 - 请选择启动模式",
            font=(FONT, 9),
            bg='#1e1e1e', fg='#808080'
        )
        self.lbl_status.pack(pady=(12, 5))

        # 退出按钮
        tk.Button(
            self.root, text="退出",
            command=self._on_close,
            font=(FONT, 9),
            bg='#3e3e3e', fg='#d4d4d4',
            activebackground='#555',
            bd=0, padx=20, pady=5, cursor='hand2'
        ).pack(pady=5)

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    # ==================== 启动逻辑 ====================

    def _launch_process(self, target, is_server=True):
        """
        跨平台启动子进程
        - 打包模式(exe)：直接运行 exe 文件
        - 开发模式(py)：用 Python 解释器运行 .py 脚本
        """
        label = "服务器" if is_server else "客户端"
        exe_name = "聊天服务器.exe" if is_server else "聊天客户端.exe"
        py_name = "server.py" if is_server else "client.py"

        if IS_FROZEN:
            # 打包后：检查同级 exe 是否存在
            target_path = os.path.join(APP_DIR, exe_name)
            if not os.path.exists(target_path):
                # 回退：尝试在 dist 目录查找
                alt_path = os.path.join(os.path.dirname(APP_DIR), 'dist', exe_name)
                if os.path.exists(alt_path):
                    target_path = alt_path
                else:
                    self.lbl_status.config(
                        text=f"❌ 找不到 {exe_name}，请确保它在同一目录",
                        fg='#f44747'
                    )
                    return None

            # 启动 exe（Windows 用 CREATE_NEW_CONSOLE 给服务器独立窗口）
            if IS_WIN:
                flags = 0
                if is_server:
                    flags = subprocess.CREATE_NEW_CONSOLE
                else:
                    flags = subprocess.DETACHED_PROCESS
                try:
                    proc = subprocess.Popen(
                        [target_path],
                        cwd=APP_DIR,
                        creationflags=flags
                    )
                    return proc
                except Exception as e:
                    self.lbl_status.config(text=f"❌ 启动{label}失败: {e}", fg='#f44747')
                    return None
            else:
                # macOS/Linux 打包暂不支持，回退到 Python 脚本
                py_target = os.path.join(APP_DIR, py_name)
                try:
                    proc = subprocess.Popen(
                        [sys.executable, py_target],
                        cwd=APP_DIR,
                        start_new_session=True
                    )
                    return proc
                except Exception as e:
                    self.lbl_status.config(text=f"❌ 启动{label}失败: {e}", fg='#f44747')
                    return None
        else:
            # 开发模式：Python 运行 .py
            py_target = os.path.join(APP_DIR, py_name)
            if not os.path.exists(py_target):
                self.lbl_status.config(
                    text=f"❌ 找不到 {py_name}",
                    fg='#f44747'
                )
                return None

            if IS_WIN:
                flags = subprocess.CREATE_NEW_CONSOLE if is_server else subprocess.DETACHED_PROCESS
                try:
                    proc = subprocess.Popen(
                        [PYTHON_EXE, py_target],
                        cwd=APP_DIR,
                        creationflags=flags
                    )
                    return proc
                except Exception as e:
                    self.lbl_status.config(text=f"❌ 启动{label}失败: {e}", fg='#f44747')
                    return None
            else:
                try:
                    proc = subprocess.Popen(
                        [PYTHON_EXE, py_target],
                        cwd=APP_DIR,
                        start_new_session=True
                    )
                    return proc
                except Exception as e:
                    self.lbl_status.config(text=f"❌ 启动{label}失败: {e}", fg='#f44747')
                    return None

    def _start_server(self):
        """启动服务器"""
        self.lbl_status.config(text="正在启动服务器...", fg='#569cd6')
        self.btn_server.config(state='disabled', text="⏳ 启动中...")
        self.root.update_idletasks()

        proc = self._launch_process(SERVER_TARGET, is_server=True)
        if proc:
            self.server_process = proc
            self.lbl_status.config(
                text="✅ 服务器已启动（新窗口）| 端口 9999",
                fg='#4ec9b0'
            )
        self.btn_server.config(state='normal', text="🖥  启动服务器")

    def _start_client(self):
        """启动客户端 GUI"""
        self.lbl_status.config(text="正在启动客户端...", fg='#569cd6')
        self.root.update_idletasks()

        proc = self._launch_process(CLIENT_TARGET, is_server=False)
        if proc:
            self.client_process = proc
            self.lbl_status.config(
                text="✅ 客户端已启动（登录后即可聊天）",
                fg='#4ec9b0'
            )

    def _start_both(self):
        """一键同时启动"""
        self.lbl_status.config(text="正在同时启动服务器和客户端...", fg='#ce9178')
        self.root.update_idletasks()

        # 先启动服务器
        self._start_server()

        # 2 秒后启动客户端
        self.root.after(2500, self._start_client)

    # ==================== 退出 ====================

    def _on_close(self):
        """退出"""
        # 不杀子进程，让它们独立运行
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == '__main__':
    Launcher().run()
