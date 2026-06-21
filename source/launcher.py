"""
聊天系统 - 图形启动菜单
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
IS_FROZEN = getattr(sys, 'frozen', False)  # PyInstaller 打包后为 True

# 定位应用目录
# PyInstaller --onefile 会将 exe 解压到临时目录运行，
# __file__ 指向临时目录，必须用 sys.executable 获取 exe 真实路径
if IS_FROZEN:
    APP_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))

# 跨平台字体
if IS_MAC:
    FONT = 'PingFang SC'
elif IS_WIN:
    FONT = 'Microsoft YaHei'
else:
    FONT = 'DejaVu Sans'

# 可执行文件 / 脚本路径
if IS_FROZEN:
    # 打包后：同级目录下的 exe
    PYTHON_EXE = sys.executable
    SERVER_TARGET = os.path.join(APP_DIR, '聊天服务器.exe')
    CLIENT_TARGET = os.path.join(APP_DIR, '聊天客户端.exe')
else:
    # 开发模式：使用 Python 运行 .py 脚本
    PYTHON_EXE = sys.executable
    SERVER_TARGET = os.path.join(APP_DIR, 'server.py')
    CLIENT_TARGET = os.path.join(APP_DIR, 'client.py')


def get_local_ip():
    """获取本机局域网 IP"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return '127.0.0.1'


class Launcher:
    """图形启动菜单"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("局域网即时聊天系统 - 启动菜单")
        self.root.geometry("550x480")
        self.root.resizable(False, False)
        self.root.configure(bg='#1e1e1e')

        self.server_process = None
        self.client_process = None
        self.local_ip = get_local_ip()

        self._build_ui()

    def _build_ui(self):
        # 标题
        title = tk.Label(
            self.root, text="💬 局域网即时聊天系统",
            font=(FONT, 18, 'bold'),
            bg='#1e1e1e', fg='#4ec9b0'
        )
        title.pack(pady=(30, 5))

        tk.Label(
            self.root, text=f"v1.0  |  基于 Socket 通信  |  {'打包版' if IS_FROZEN else '开发版'}",
            font=(FONT, 9),
            bg='#1e1e1e', fg='#6a6a6a'
        ).pack(pady=(0, 12))

        # IP 信息
        ip_frame = tk.Frame(self.root, bg='#2d2d2d', padx=15, pady=10)
        ip_frame.pack(fill=tk.X, padx=40, pady=5)
        tk.Label(
            ip_frame,
            text=f"🖥 本机 IP: {self.local_ip}  |  端口: 9999",
            font=(FONT, 10), bg='#2d2d2d', fg='#d4d4d4'
        ).pack()

        # 功能说明
        info_frame = tk.Frame(self.root, bg='#2d2d2d', padx=15, pady=10)
        info_frame.pack(fill=tk.X, padx=40, pady=(12, 5))
        for text in [
            "功能：公共聊天 | 私聊 | 聊天室 | 文件传输 | 表情包",
            "使用：先在一台电脑启动服务器，再启动客户端"
        ]:
            tk.Label(
                info_frame, text=text,
                font=(FONT, 9), bg='#2d2d2d', fg='#808080'
            ).pack(anchor=tk.W)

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
