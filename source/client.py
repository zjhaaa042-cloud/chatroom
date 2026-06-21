"""
统一聊天系统 - 图形客户端
整合步骤一~四全部功能：
  - tkinter 图形界面（深色主题）
  - 公共频道聊天
  - 私聊（/pm）
  - 聊天室（/create /join /leave /room）
  - 文件传输（发送/接收）
  - 表情包快捷发送
  - 在线用户列表
  - 帮助系统
  - 消息自动滚动
"""

import socket
import threading
import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox, simpledialog
import struct
import os
import sys

from config import (
    DEFAULT_SERVER_IP, DEFAULT_SERVER_PORT, BUFFER_SIZE,
    DOWNLOAD_DIR, EMOJI_LIST, HELP_TEXT, THEME
)


class ChatClient:
    """统一聊天客户端（全功能 GUI）"""

    def __init__(self):
        # 网络相关
        self.socket = None
        self.username = ''
        self.running = False

        # 文件传输暂存
        self._pending_file_target = None
        self._receiving_file = None

        # 构建 GUI
        self._build_gui()
        self._show_login()

    # ==================== GUI 构建 ====================

    def _build_gui(self):
        """构建主界面"""
        self.root = tk.Tk()
        self.root.title("局域网即时聊天系统")
        self.root.geometry("850x700")
        self.root.minsize(600, 450)
        self.root.configure(bg=THEME['bg_dark'])

        # 样式
        style = ttk.Style()
        style.theme_use('clam')

        # ---------- 顶部：标题栏 ----------
        title_bar = tk.Frame(self.root, bg='#007acc', height=36)
        title_bar.pack(fill=tk.X)
        title_bar.pack_propagate(False)

        self.lbl_title = tk.Label(
            title_bar, text="🟡 未连接",
            bg='#007acc', fg='white',
            font=(THEME['font_family'], 11, 'bold')
        )
        self.lbl_title.pack(side=tk.LEFT, padx=12, pady=6)

        self.lbl_online = tk.Label(
            title_bar, text="",
            bg='#007acc', fg='#b8d8f0',
            font=(THEME['font_family'], 9)
        )
        self.lbl_online.pack(side=tk.RIGHT, padx=12, pady=6)

        # ---------- 主内容区 ----------
        main = tk.Frame(self.root, bg=THEME['bg_dark'])
        main.pack(fill=tk.BOTH, expand=True, padx=6, pady=(6, 0))

        # ---- 聊天显示区 ----
        chat_frame = tk.LabelFrame(
            main, text=" 消息记录 ", font=(THEME['font_family'], 9),
            fg=THEME['fg_system'], bg=THEME['bg_dark'],
        )
        chat_frame.pack(fill=tk.BOTH, expand=True)

        self.chat_box = scrolledtext.ScrolledText(
            chat_frame, wrap=tk.WORD, state='disabled',
            font=(THEME['font_family'], THEME['font_size']),
            bg=THEME['bg_dark'], fg=THEME['fg_primary'],
            insertbackground='white', relief=tk.FLAT,
            selectbackground='#264f78'
        )
        self.chat_box.pack(fill=tk.BOTH, expand=True, padx=3, pady=3)

        # 消息标签样式
        self.chat_box.tag_config('time',    foreground='#6a6a6a', font=(THEME['font_family'], 8))
        self.chat_box.tag_config('system',  foreground=THEME['fg_system'], font=(THEME['font_family'], 9, 'italic'))
        self.chat_box.tag_config('public',  foreground=THEME['fg_primary'])
        self.chat_box.tag_config('private', foreground=THEME['fg_private'])
        self.chat_box.tag_config('room',    foreground=THEME['fg_room'])
        self.chat_box.tag_config('self',    foreground=THEME['fg_self'])
        self.chat_box.tag_config('file',    foreground=THEME['fg_file'])
        self.chat_box.tag_config('error',   foreground=THEME['fg_error'])

        # ---- 工具栏 ----
        toolbar = tk.Frame(main, bg=THEME['bg_dark'], height=38)
        toolbar.pack(fill=tk.X, pady=(4, 2))
        toolbar.pack_propagate(False)

        btn_style = {'font': (THEME['font_family'], 9), 'padx': 8, 'pady': 3}

        self.btn_emoji = tk.Button(toolbar, text="😀 表情", command=self._open_emoji, **btn_style)
        self.btn_emoji.pack(side=tk.LEFT, padx=2)

        self.btn_file = tk.Button(toolbar, text="📁 发文件", command=self._send_file, **btn_style)
        self.btn_file.pack(side=tk.LEFT, padx=2)

        self.btn_users = tk.Button(toolbar, text="👥 在线用户", command=self._show_users, **btn_style)
        self.btn_users.pack(side=tk.LEFT, padx=2)

        self.btn_help = tk.Button(toolbar, text="❓ 帮助", command=self._show_help, **btn_style)
        self.btn_help.pack(side=tk.LEFT, padx=2)

        self.btn_clear = tk.Button(toolbar, text="🗑 清屏", command=self._clear_chat, **btn_style)
        self.btn_clear.pack(side=tk.LEFT, padx=2)

        # 分隔线
        tk.Frame(main, bg='#3e3e3e', height=1).pack(fill=tk.X)

        # ---------- 输入区 ----------
        input_frame = tk.Frame(main, bg=THEME['bg_dark'])
        input_frame.pack(fill=tk.X, pady=(4, 6))

        self.input_box = tk.Text(
            input_frame, height=3,
            font=(THEME['font_family'], THEME['font_size']),
            bg=THEME['bg_input'], fg=THEME['fg_primary'],
            insertbackground='white', wrap=tk.WORD,
            relief=tk.FLAT, padx=8, pady=6
        )
        self.input_box.pack(fill=tk.X, side=tk.LEFT, expand=True, padx=(0, 6))

        # 回车绑定
        self.input_box.bind('<Return>', self._on_enter)
        self.input_box.bind('<Shift-Return>', self._on_shift_enter)

        send_btn = tk.Button(
            input_frame, text="发送 ⏎", command=self._send_text,
            width=10, font=(THEME['font_family'], 10, 'bold'),
            bg='#007acc', fg='white', activebackground='#005a9e',
            relief=tk.FLAT, cursor='hand2'
        )
        send_btn.pack(side=tk.RIGHT, fill=tk.Y)

        # ---------- 状态栏 ----------
        self.status_var = tk.StringVar(value="准备连接...")
        status = tk.Label(
            self.root, textvariable=self.status_var,
            anchor=tk.W, bg='#007acc', fg='white',
            font=(THEME['font_family'], 9), padx=10, pady=3
        )
        status.pack(side=tk.BOTTOM, fill=tk.X)

        # 窗口关闭
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    # ==================== 登录对话框 ====================

    def _show_login(self):
        """显示登录对话框（IP/端口分离 + 自动搜索）"""
        dlg = tk.Toplevel(self.root)
        dlg.title("登录")
        dlg.geometry("420x400")
        dlg.resizable(False, False)
        dlg.transient(self.root)
        dlg.grab_set()
        dlg.configure(bg='#f0f0f0')

        # 居中
        dlg.update_idletasks()
        self.root.update_idletasks()
        rx, ry = self.root.winfo_x(), self.root.winfo_y()
        rw, rh = self.root.winfo_width(), self.root.winfo_height()
        dx = rx + (rw - 420) // 2
        dy = ry + (rh - 400) // 2
        dlg.geometry(f"+{dx}+{dy}")

        tk.Label(dlg, text="💬 局域网即时聊天系统",
                 font=(THEME['font_family'], 14, 'bold'), bg='#f0f0f0').pack(pady=(20, 10))

        # ---- 用户名 ----
        f1 = tk.Frame(dlg, bg='#f0f0f0')
        f1.pack(pady=4, fill=tk.X, padx=50)
        tk.Label(f1, text="用户名：", font=(THEME['font_family'], 10), bg='#f0f0f0').pack(side=tk.LEFT)
        self.var_username = tk.StringVar()
        e1 = tk.Entry(f1, textvariable=self.var_username, font=(THEME['font_family'], 10), width=20)
        e1.pack(side=tk.LEFT, padx=4)
        e1.focus_set()

        # ---- 服务器 IP ----
        f2 = tk.Frame(dlg, bg='#f0f0f0')
        f2.pack(pady=4, fill=tk.X, padx=50)
        tk.Label(f2, text="IP 地址：", font=(THEME['font_family'], 10), bg='#f0f0f0').pack(side=tk.LEFT)
        self.var_ip = tk.StringVar(value=DEFAULT_SERVER_IP)
        e2 = tk.Entry(f2, textvariable=self.var_ip, font=(THEME['font_family'], 10), width=20)
        e2.pack(side=tk.LEFT, padx=4)

        # ---- 端口 ----
        f3 = tk.Frame(dlg, bg='#f0f0f0')
        f3.pack(pady=4, fill=tk.X, padx=50)
        tk.Label(f3, text="端  口：", font=(THEME['font_family'], 10), bg='#f0f0f0').pack(side=tk.LEFT)
        self.var_port = tk.StringVar(value=str(DEFAULT_SERVER_PORT))
        e3 = tk.Entry(f3, textvariable=self.var_port, font=(THEME['font_family'], 10), width=10)
        e3.pack(side=tk.LEFT, padx=4)

        # ---- 搜索按钮 ----
        search_frame = tk.Frame(dlg, bg='#f0f0f0')
        search_frame.pack(pady=(10, 2), fill=tk.X, padx=50)

        self.btn_scan = tk.Button(
            search_frame, text="🔍 自动搜索局域网聊天室",
            command=lambda: self._scan_network(dlg),
            font=(THEME['font_family'], 9),
            bg='#388a34', fg='white',
            activebackground='#4da649',
            relief=tk.FLAT, cursor='hand2',
            padx=10, pady=4
        )
        self.btn_scan.pack(side=tk.LEFT)

        # ---- 搜索结果 ----
        self.lbl_scan_status = tk.Label(
            dlg, text="", font=(THEME['font_family'], 8),
            bg='#f0f0f0', fg='#808080'
        )
        self.lbl_scan_status.pack()

        # 搜索结果列表
        list_frame = tk.Frame(dlg, bg='#f0f0f0')
        list_frame.pack(pady=2, fill=tk.BOTH, expand=True, padx=50)
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.server_listbox = tk.Listbox(
            list_frame, height=4,
            font=(THEME['font_family'], 9),
            yscrollcommand=scrollbar.set,
            selectmode=tk.SINGLE,
            bg='#ffffff', fg='#333333'
        )
        self.server_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.server_listbox.yview)
        self.server_listbox.bind('<<ListboxSelect>>', self._on_server_select)

        # ---- 登录按钮 ----
        btn_frame = tk.Frame(dlg, bg='#f0f0f0')
        btn_frame.pack(pady=(8, 15))

        def do_login():
            name = self.var_username.get().strip()
            if not name:
                messagebox.showwarning("提示", "请输入用户名", parent=dlg)
                return
            ip = self.var_ip.get().strip()
            port_str = self.var_port.get().strip()
            try:
                port = int(port_str)
                if port < 1 or port > 65535:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("提示", "端口号无效 (1-65535)", parent=dlg)
                return

            self.username = name
            dlg.destroy()
            self._connect(ip, port)

        tk.Button(btn_frame, text="进入聊天", command=do_login,
                  font=(THEME['font_family'], 10, 'bold'),
                  bg='#007acc', fg='white', width=14, pady=4,
                  relief=tk.FLAT, cursor='hand2').pack(side=tk.LEFT, padx=3)

        tk.Button(btn_frame, text="取消", command=self.root.destroy,
                  font=(THEME['font_family'], 10),
                  bg='#888', fg='white', width=8, pady=4,
                  relief=tk.FLAT, cursor='hand2').pack(side=tk.LEFT, padx=3)

        dlg.bind('<Return>', lambda e: do_login())

    # ==================== 局域网扫描 ====================

    def _scan_network(self, parent_dlg):
        """扫描局域网中运行聊天服务器的机器"""
        self.btn_scan.config(state='disabled', text="⏳ 扫描中...")
        self.lbl_scan_status.config(text="正在扫描局域网...", fg='#569cd6')
        self.server_listbox.delete(0, tk.END)
        parent_dlg.update_idletasks()

        # 后台线程扫描
        import threading
        threading.Thread(
            target=self._do_scan,
            args=(parent_dlg,),
            daemon=True
        ).start()

    def _do_scan(self, parent_dlg):
        """实际扫描逻辑（后台线程）"""
        found = []

        try:
            # 获取本机局域网段
            local_ip = self._get_local_ip()
            parts = local_ip.split('.')
            if len(parts) == 4 and parts[0] in ('192', '172', '10'):
                subnet = f"{parts[0]}.{parts[1]}.{parts[2]}."
            else:
                # fallback: 常见局域网段
                subnets_to_scan = ['192.168.1.', '192.168.0.', '10.0.0.']
                subnet = subnets_to_scan[0]
        except Exception:
            subnets_to_scan = ['192.168.1.', '192.168.0.']
            subnet = subnets_to_scan[0]

        port = int(self.var_port.get().strip() or '9999')

        # 扫描当前网段 .1 - .254
        ips_to_check = [f"{subnet}{i}" for i in range(1, 255)]

        # 先检查网管/常用IP（更快找到）
        priority_ips = [f"{subnet}1", f"{subnet}2", local_ip]
        ips_to_check = priority_ips + [ip for ip in ips_to_check if ip not in priority_ips]

        # 限制扫描数量，避免太慢
        max_scan = 100
        checked = 0

        import socket as sock_module
        for ip in ips_to_check:
            if checked >= max_scan:
                break
            try:
                s = sock_module.socket(sock_module.AF_INET, sock_module.SOCK_STREAM)
                s.settimeout(0.15)  # 快速超时
                result = s.connect_ex((ip, port))
                s.close()
                if result == 0:
                    found.append(ip)
                    # 实时更新 UI
                    self.root.after(0, lambda ip=ip: self._add_scan_result(ip))
                checked += 1
            except Exception:
                checked += 1
                continue

        # 扫描完成
        self.root.after(0, lambda: self._scan_done(parent_dlg, found))

    def _add_scan_result(self, ip):
        """添加单个扫描结果到列表"""
        self.server_listbox.insert(tk.END, f"🟢 {ip}:{self.var_port.get()}")

    def _scan_done(self, parent_dlg, found):
        """扫描完成回调"""
        self.btn_scan.config(state='normal', text="🔍 自动搜索局域网聊天室")

        if found:
            self.lbl_scan_status.config(
                text=f"✅ 找到 {len(found)} 个聊天服务器，点击选择",
                fg='#388a34'
            )
        else:
            self.lbl_scan_status.config(
                text="❌ 未找到服务器，请手动输入 IP",
                fg='#c5610a'
            )
            # 添加手动提示
            self.server_listbox.insert(tk.END, "（未找到，请手动输入 IP 地址）")

    def _on_server_select(self, event):
        """点击搜索结果时自动填入 IP"""
        selection = self.server_listbox.curselection()
        if not selection:
            return

        text = self.server_listbox.get(selection[0])
        # 格式: "🟢 IP:PORT"（🟢 1字符 + 空格 + IP + : + PORT）
        if text.startswith("🟢 "):
            addr = text[3:]  # 去掉 "🟢 "（emoji 1字符 + 空格 1字符 = 2字符... 等等，🟢是1个Unicode码点）
                              # 实际: "🟢 192.168.1.1:9999"
                              #       0123456...
                              # 🟢 在 Python 3 中算 1 个字符
                              # 所以 text[2:] 才是去掉 "🟢"
            addr = text[2:]  # 正确去掉 "🟢"
            if ':' in addr:
                ip, port = addr.rsplit(':', 1)
                self.var_ip.set(ip)
                self.var_port.set(port)

    @staticmethod
    def _get_local_ip():
        """获取本机局域网 IP"""
        import socket as sock_module
        try:
            s = sock_module.socket(sock_module.AF_INET, sock_module.SOCK_DGRAM)
            s.connect(('8.8.8.8', 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception:
            return '127.0.0.1'

    # ==================== 网络连接 ====================

    def _connect(self, host, port):
        """连接服务器"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((host, port))
            self.running = True

            # 登录流程
            prompt = self.socket.recv(1024).decode('utf-8')
            self.socket.sendall(self.username.encode('utf-8'))

            # 更新界面
            self.root.title(f"局域网即时聊天 - {self.username}")
            self.lbl_title.config(text=f"🟢 {self.username}")
            self.status_var.set(f"已连接到 {host}:{port}")

            # 启动接收线程
            threading.Thread(target=self._receive_loop, daemon=True).start()

            self._display("[系统] 正在连接服务器...\n", 'system')

        except ConnectionRefusedError:
            messagebox.showerror("连接失败", f"无法连接 {host}:{port}\n请先启动服务器！")
            self.root.destroy()
        except Exception as e:
            messagebox.showerror("连接错误", str(e))
            self.root.destroy()

    # ==================== 接收循环 ====================

    def _receive_loop(self):
        """接收消息的主循环（后台线程）"""
        try:
            while self.running:
                data = self.socket.recv(BUFFER_SIZE)
                if not data:
                    self._display("\n[系统] 与服务器断开连接\n", 'error')
                    self.running = False
                    break

                self._process_incoming(data)

        except ConnectionResetError:
            self._display("\n[系统] 连接被重置\n", 'error')
        except Exception as e:
            if self.running:
                self._display(f"\n[!] 错误: {e}\n", 'error')
        finally:
            self.running = False
            self.root.after(0, lambda: self.status_var.set("已断开连接"))
            self.root.after(0, lambda: self.lbl_title.config(text="🔴 已断开"))

    def _process_incoming(self, data):
        """处理接收到的数据"""
        # 检查文件接收头部
        try:
            if len(data) >= 4:
                potential_header_len = struct.unpack('!I', data[:4])[0]
                if 10 < potential_header_len < 1024:
                    header = data[4:4 + potential_header_len].decode('utf-8', errors='ignore')
                    if header.startswith('/FILE_RECV|'):
                        # 文件接收
                        self._handle_file_receive(header, data[4 + potential_header_len:])
                        return
        except Exception:
            pass

        # 检查文件就绪通知
        try:
            text = data.decode('utf-8')
            if text.startswith('/FILE_READY|'):
                self._handle_file_ready(text)
                return
        except UnicodeDecodeError:
            return

        # 普通文本消息
        try:
            text = data.decode('utf-8').strip()
        except UnicodeDecodeError:
            return

        if not text:
            return

        # 解析标签类型
        if text.startswith('[系统]') or text.startswith('[!]'):
            tag = 'system'
        elif text.startswith('[私聊]'):
            tag = 'private'
        elif text.startswith('[文件]'):
            tag = 'file'
        elif text.startswith('[') and '聊天室' in text:
            tag = 'room'
        elif text.startswith('['):
            # [房间名] 开头
            tag = 'room'
        else:
            tag = 'public'

        # 在线人数提取
        if '人在线' in text or '加入' in text or '离开' in text:
            self.root.after(0, self._update_online_hint)

        self._display(text + '\n', tag)

    def _update_online_hint(self):
        """更新在线提示"""
        self.lbl_online.config(text="👥 有新动态")

    # ==================== 文件传输 ====================

    def _send_file(self):
        """发送文件流程"""
        if not self.running:
            messagebox.showwarning("提示", "未连接到服务器")
            return

        target = self._ask_target_user()
        if not target:
            return

        target = target.strip()
        self.socket.sendall(f"/file {target}".encode('utf-8'))

    def _ask_target_user(self):
        """非模态询问接收文件用户名"""
        result = [None]  # 用列表捕获返回值

        dlg = tk.Toplevel(self.root)
        dlg.title("发送文件 - 可同时聊天")
        dlg.geometry("340x160")
        dlg.transient(self.root)
        dlg.configure(bg='#f0f0f0')
        dlg.resizable(False, False)

        # 居中
        dlg.update_idletasks()
        rx, ry = self.root.winfo_x(), self.root.winfo_y()
        rw, rh = self.root.winfo_width(), self.root.winfo_height()
        dx = rx + (rw - 340) // 2
        dy = ry + (rh - 160) // 2
        dlg.geometry(f"+{dx}+{dy}")

        tk.Label(dlg, text="接收文件的用户名:",
                 font=(THEME['font_family'], 10), bg='#f0f0f0').pack(pady=(20, 8))

        var_name = tk.StringVar()
        entry = tk.Entry(dlg, textvariable=var_name,
                        font=(THEME['font_family'], 10), width=22)
        entry.pack(pady=2)
        entry.focus_set()

        def confirm():
            result[0] = var_name.get().strip()
            dlg.destroy()

        def cancel():
            dlg.destroy()

        btn_frame = tk.Frame(dlg, bg='#f0f0f0')
        btn_frame.pack(pady=12)
        tk.Button(btn_frame, text="确定", command=confirm,
                  bg='#007acc', fg='white', width=8,
                  font=(THEME['font_family'], 9)).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="取消", command=cancel,
                  bg='#888', fg='white', width=8,
                  font=(THEME['font_family'], 9)).pack(side=tk.LEFT, padx=5)

        dlg.bind('<Return>', lambda e: confirm())
        dlg.wait_window()
        return result[0]

    def _handle_file_ready(self, text):
        """服务器回复文件就绪，打开文件选择器"""
        parts = text.split('|')
        if len(parts) < 3:
            return
        target_name = parts[1]
        target_id = parts[2]

        self.root.after(0, lambda: self._select_and_send(target_name, target_id))

    def _select_and_send(self, target_name, target_id):
        """选择文件并发送"""
        filepath = filedialog.askopenfilename(title=f"选择文件发送给 {target_name}")
        if not filepath:
            self._display("[系统] 取消发送\n", 'system')
            return

        try:
            filename = os.path.basename(filepath)
            file_size = os.path.getsize(filepath)

            with open(filepath, 'rb') as f:
                file_data = f.read()

            # 打包: 4字节头部长 + 头部 + 文件数据
            header = f"/FILE|{target_id}|{filename}|{file_size}"
            header_bytes = header.encode('utf-8')
            header_len = struct.pack('!I', len(header_bytes))

            self.socket.sendall(header_len + header_bytes + file_data)
            self._display(f"[文件] 正在发送 '{filename}' ({self._fmt_size(file_size)}) 给 {target_name}...\n", 'file')

        except Exception as e:
            self._display(f"[!] 发送失败: {e}\n", 'error')

    def _handle_file_receive(self, header, file_data):
        """处理接收到的文件"""
        parts = header.split('|')
        if len(parts) < 4:
            return

        sender = parts[1]
        filename = parts[2]
        file_size = int(parts[3])

        # 保存文件
        os.makedirs(DOWNLOAD_DIR, exist_ok=True)
        base, ext = os.path.splitext(filename)
        save_path = os.path.join(DOWNLOAD_DIR, filename)
        counter = 1
        while os.path.exists(save_path):
            save_path = os.path.join(DOWNLOAD_DIR, f"{base}({counter}){ext}")
            counter += 1

        with open(save_path, 'wb') as f:
            f.write(file_data)

        actual_size = len(file_data)
        self._display(
            f"[文件] 收到 {sender} 的文件: {os.path.basename(save_path)} ({self._fmt_size(actual_size)})\n",
            'file'
        )

    @staticmethod
    def _fmt_size(size):
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024:
                return f"{size:.1f}{unit}"
            size /= 1024
        return f"{size:.1f}TB"

    # ==================== 文本发送 ====================

    def _send_text(self):
        """发送输入框中的文本"""
        if not self.running:
            messagebox.showwarning("提示", "未连接到服务器")
            return

        text = self.input_box.get('1.0', tk.END).strip()
        if not text:
            return

        try:
            self.socket.sendall(text.encode('utf-8'))
        except Exception as e:
            self._display(f"[!] 发送失败: {e}\n", 'error')
            return

        # 本地回显
        if text.startswith('/'):
            if text.startswith('/pm '):
                parts = text.split(maxsplit=2)
                if len(parts) >= 3:
                    self._display(f"[私聊] 你 -> {parts[1]}: {parts[2]}\n", 'private')
            elif text.startswith('/room '):
                parts = text.split(maxsplit=1)
                if len(parts) >= 2:
                    self._display(f"[房间] 你: {parts[1]}\n", 'room')
        else:
            self._display(f"[公共] 你: {text}\n", 'self')

        self.input_box.delete('1.0', tk.END)

    # ==================== 按键处理 ====================

    def _on_enter(self, event):
        self._send_text()
        return 'break'

    def _on_shift_enter(self, event):
        self.input_box.insert(tk.INSERT, '\n')
        return 'break'

    # ==================== 工具栏功能 ====================

    def _open_emoji(self):
        """表情选择窗口（非模态，不影响聊天）"""
        win = tk.Toplevel(self.root)
        win.title("选择表情 - 可同时聊天")
        win.geometry("320x240")
        win.transient(self.root)
        # 不调用 grab_set()，保持主窗口可操作
        win.configure(bg='#f0f0f0')

        tk.Label(win, text="点击表情即可发送", font=(THEME['font_family'], 10),
                 bg='#f0f0f0').pack(pady=8)

        grid = tk.Frame(win, bg='#f0f0f0')
        grid.pack(padx=10, pady=5)

        for i, emoji in enumerate(EMOJI_LIST):
            row, col = divmod(i, 6)
            btn = tk.Button(grid, text=emoji, font=(THEME['font_family'], 16),
                          width=2, height=1, relief=tk.FLAT,
                          command=lambda e=emoji: self._send_emoji(e, win))
            btn.grid(row=row, column=col, padx=3, pady=3)

    def _send_emoji(self, emoji, window=None):
        """发送表情"""
        if not self.running:
            return
        try:
            self.socket.sendall(emoji.encode('utf-8'))
            self._display(f"[公共] 你: {emoji}\n", 'self')
        except Exception as e:
            self._display(f"[!] 发送失败: {e}\n", 'error')
        if window:
            window.destroy()

    def _show_users(self):
        """查看在线用户"""
        if not self.running:
            return
        try:
            self.socket.sendall('/list'.encode('utf-8'))
        except Exception as e:
            self._display(f"[!] 请求失败: {e}\n", 'error')

    def _show_help(self):
        """显示帮助（非模态窗口，不影响聊天）"""
        win = tk.Toplevel(self.root)
        win.title("命令帮助 - 可同时聊天")
        win.geometry("480x420")
        win.transient(self.root)
        win.configure(bg='#f0f0f0')

        # 居中
        win.update_idletasks()
        rx, ry = self.root.winfo_x(), self.root.winfo_y()
        rw, rh = self.root.winfo_width(), self.root.winfo_height()
        dx = rx + (rw - 480) // 2
        dy = ry + (rh - 420) // 2
        win.geometry(f"+{dx}+{dy}")

        tk.Label(win, text="💡 命令帮助",
                 font=(THEME['font_family'], 14, 'bold'),
                 bg='#f0f0f0').pack(pady=(15, 10))

        text_frame = tk.Frame(win, bg='#f0f0f0')
        text_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=5)

        help_box = scrolledtext.ScrolledText(
            text_frame, wrap=tk.WORD, width=52, height=16,
            font=(THEME['font_family'], 10),
            bg='#1e1e1e', fg='#d4d4d4'
        )
        help_box.pack(fill=tk.BOTH, expand=True)
        help_box.insert('1.0', HELP_TEXT)
        help_box.config(state='disabled')

        tk.Button(win, text="关闭", command=win.destroy,
                  font=(THEME['font_family'], 10),
                  bg='#007acc', fg='white', width=10, pady=3,
                  relief=tk.FLAT, cursor='hand2').pack(pady=(5, 15))

    def _clear_chat(self):
        """清屏"""
        self.chat_box.config(state='normal')
        self.chat_box.delete('1.0', tk.END)
        self.chat_box.config(state='disabled')

    # ==================== 显示消息 ====================

    def _display(self, message, tag='public'):
        """线程安全地在聊天框显示消息"""
        def _do():
            self.chat_box.config(state='normal')
            self.chat_box.insert(tk.END, message, tag)
            self.chat_box.see(tk.END)
            self.chat_box.config(state='disabled')

        if threading.current_thread() is threading.main_thread():
            _do()
        else:
            self.root.after(0, _do)

    # ==================== 关闭 ====================

    def _on_close(self):
        """窗口关闭处理"""
        self.running = False
        if self.socket:
            try:
                self.socket.sendall('/quit'.encode('utf-8'))
                self.socket.close()
            except Exception:
                pass
        self.root.destroy()

    def run(self):
        """启动客户端"""
        self.root.mainloop()


# ==================== 入口 ====================

if __name__ == '__main__':
    ChatClient().run()
