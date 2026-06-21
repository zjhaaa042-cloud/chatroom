"""
统一聊天系统 - 服务器端
整合步骤一~四全部功能：
  - 多线程并发连接处理
  - 公共频道消息广播
  - 私聊（/pm）
  - 聊天室（/create /join /leave /room）
  - 在线用户查询（/list）
  - 文件传输中继（/file）
  - 表情包消息中继
  - 用户上下线通知
  - 线程安全的数据管理
"""

import socket
import threading
import struct
import time
import sys
import tkinter as tk
from tkinter import scrolledtext
from config import (
    SERVER_HOST, SERVER_PORT, MAX_CONNECTIONS, BUFFER_SIZE
)


class ChatServer:
    """统一聊天服务器"""

    def __init__(self, host=SERVER_HOST, port=SERVER_PORT):
        self.host = host
        self.port = port
        self.server_socket = None
        self.running = False
        self._gui = None  # GUI 引用（可选）

        # 在线客户端: {socket: {socket, addr, username, room}}
        self.clients = {}

        # 聊天室: {room_name: set(socket, ...)}
        self.rooms = {}

        # 线程锁
        self.clients_lock = threading.Lock()
        self.rooms_lock = threading.Lock()

    def _gui_log(self, msg, tag='info'):
        if self._gui:
            self._gui.log(msg, tag)

    def _update_gui_users(self):
        """更新 GUI 在线用户列表"""
        if not self._gui:
            return
        gui = self._gui
        with self.clients_lock:
            usernames = [info['username'] for info in self.clients.values()]
            rooms_info = {}
            with self.rooms_lock:
                for rn, members in self.rooms.items():
                    rooms_info[rn] = len(members)

        def _do():
            gui.online_count.config(text=f"{len(usernames)} 人在线")
            gui.users_listbox.delete(0, tk.END)
            for u in sorted(usernames):
                gui.users_listbox.insert(tk.END, f"🟢 {u}")
            if rooms_info:
                txt = ' | '.join(f"{rn}({n}人)" for rn, n in rooms_info.items())
                gui.rooms_label.config(text=txt, fg='#4caf50')
            else:
                gui.rooms_label.config(text="无活跃房间", fg='#868e96')

        if threading.current_thread() is threading.main_thread():
            _do()
        else:
            self._gui.root.after(0, _do)

    # ==================== 启动与停止 ====================

    def start(self):
        """启动服务器"""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        try:
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(MAX_CONNECTIONS)
            self.running = True

            print("=" * 60)
            print("  局域网即时聊天系统 - 服务器")
            print("=" * 60)
            print(f"  监听地址: {self.host}:{self.port}")
            print(f"  功能: 公共聊天 | 私聊 | 聊天室 | 文件传输 | 表情")
            print(f"  按 Ctrl+C 停止服务器")
            print("=" * 60)

            while self.running:
                try:
                    client_socket, client_addr = self.server_socket.accept()
                    thread = threading.Thread(
                        target=self._handle_client,
                        args=(client_socket, client_addr),
                        daemon=True
                    )
                    thread.start()
                except OSError:
                    break  # 服务器已关闭

        except KeyboardInterrupt:
            print("\n[*] 正在关闭服务器...")
        except Exception as e:
            print(f"[!] 服务器启动失败: {e}")
        finally:
            self.shutdown()

    def shutdown(self):
        """关闭服务器，清理所有连接"""
        self.running = False

        with self.clients_lock:
            for sock in list(self.clients.keys()):
                try:
                    self._send_text(sock, "[系统] 服务器已关闭，再见！")
                    sock.close()
                except Exception:
                    pass
            self.clients.clear()

        with self.rooms_lock:
            self.rooms.clear()

        if self.server_socket:
            try:
                self.server_socket.close()
            except Exception:
                pass

        print("[*] 服务器已关闭")

    # ==================== 客户端处理 ====================

    def _handle_client(self, client_socket, client_addr):
        """处理单个客户端的所有通信"""
        username = None

        try:
            # ---- 阶段1: 登录 ----
            self._send_text(client_socket, "[系统] 请输入你的用户名: ")
            raw = client_socket.recv(1024)
            if not raw:
                return
            username = raw.decode('utf-8').strip()
            if not username:
                client_socket.close()
                return

            # 注册客户端
            with self.clients_lock:
                self.clients[client_socket] = {
                    'socket': client_socket,
                    'addr': client_addr,
                    'username': username,
                    'room': None
                }

            print(f"[+] {username} 上线 ({client_addr[0]}:{client_addr[1]}) [{len(self.clients)}人在线]")
            self._gui_log(f"🟢 {username} 上线", 'conn')
            self._update_gui_users()

            # 欢迎消息
            self._send_text(client_socket,
                f"[系统] 欢迎 {username}！当前在线 {len(self.clients)} 人 | 输入 /help 查看命令")

            # 广播上线
            self._broadcast(f"[系统] {username} 加入了聊天室！", exclude=client_socket)

            # ---- 阶段2: 消息循环 ----
            while self.running:
                data = client_socket.recv(BUFFER_SIZE)
                if not data:
                    break

                # 判断是否为文件传输数据包
                if data[:4] == b'\x00\x00\x00' or self._is_file_packet(data):
                    # 尝试解析文件传输
                    try:
                        header_len = struct.unpack('!I', data[:4])[0]
                        if 10 < header_len < 1024:  # 合理的头部长度
                            header = data[4:4 + header_len].decode('utf-8')
                            if header.startswith('/FILE|'):
                                self._handle_file_transfer(client_socket, data, username)
                                continue
                    except Exception:
                        pass

                # 普通文本消息
                try:
                    message = data.decode('utf-8').strip()
                except UnicodeDecodeError:
                    continue

                if not message:
                    continue

                if message.lower() == '/quit':
                    break

                # 路由：命令 or 普通消息
                if message.startswith('/'):
                    self._route_command(client_socket, message, username)
                else:
                    self._route_public_chat(client_socket, message, username)

        except (ConnectionResetError, ConnectionAbortedError):
            pass
        except Exception as e:
            print(f"[!] {username} 处理异常: {e}")
            self._gui_log(f"⚠ {username} 异常断开: {e}", 'warn')
        finally:
            # ---- 阶段3: 离线清理 ----
            self._handle_disconnect(client_socket, username)

    # ==================== 消息路由 ====================

    def _route_command(self, client_socket, message, username):
        """路由斜杠命令"""
        parts = message.split(maxsplit=1)
        cmd = parts[0].lower()
        args_str = parts[1] if len(parts) > 1 else ''

        handlers = {
            '/help':   self._cmd_help,
            '/list':   self._cmd_list,
            '/pm':     self._cmd_pm,
            '/create': self._cmd_create_room,
            '/join':   self._cmd_join_room,
            '/leave':  self._cmd_leave_room,
            '/room':   self._cmd_room_chat,
            '/file':   self._cmd_file,
        }

        handler = handlers.get(cmd)
        if handler:
            handler(client_socket, args_str, username)
        else:
            self._send_text(client_socket, f"[系统] 未知命令: {cmd}，输入 /help 查看帮助")

    def _route_public_chat(self, client_socket, message, username):
        """公共频道发言"""
        formatted = f"[公共] {username}: {message}"
        print(f"[公共] {formatted}")
        self._gui_log(f"💬 {formatted}", 'info')
        self._broadcast(formatted, exclude=client_socket)

    # ==================== 命令实现 ====================

    def _cmd_help(self, sock, args, username):
        from config import HELP_TEXT
        self._send_text(sock, HELP_TEXT)

    def _cmd_list(self, sock, args, username):
        """查看在线用户和聊天室"""
        with self.clients_lock:
            lines = [f"\n--- 在线用户 ({len(self.clients)}) ---"]
            for s, info in self.clients.items():
                room = info.get('room')
                tag = f" [房间: {room}]" if room else ""
                lines.append(f"  · {info['username']}{tag}")

        with self.rooms_lock:
            if self.rooms:
                lines.append(f"\n--- 聊天室 ({len(self.rooms)}) ---")
                for rn, members in self.rooms.items():
                    lines.append(f"  · {rn} ({len(members)}人)")

        self._send_text(sock, '\n'.join(lines))

    def _cmd_pm(self, sock, args, username):
        """私聊: /pm 用户名 消息"""
        parts = args.split(maxsplit=1)
        if len(parts) < 2:
            self._send_text(sock, "[系统] 用法: /pm <用户名> <消息>")
            return

        target_name = parts[0].strip()
        msg = parts[1].strip()
        target = self._find_client_by_name(target_name)

        if target is None:
            self._send_text(sock, f"[系统] 用户 '{target_name}' 不在线")
            return
        if target == sock:
            self._send_text(sock, "[系统] 不能给自己发私聊")
            return

        self._send_text(target, f"[私聊] {username}: {msg}")
        self._send_text(sock, f"[私聊] 你 -> {target_name}: {msg}")

    def _cmd_create_room(self, sock, args, username):
        """创建聊天室: /create 房间名"""
        room_name = args.strip()
        if not room_name:
            self._send_text(sock, "[系统] 用法: /create <房间名>")
            return

        with self.rooms_lock:
            if room_name in self.rooms:
                self._send_text(sock, f"[系统] 聊天室 '{room_name}' 已存在")
                return
            self.rooms[room_name] = set()

        self._send_text(sock, f"[系统] 聊天室 '{room_name}' 创建成功！使用 /join {room_name} 加入")
        print(f"[房间] {username} 创建了聊天室 '{room_name}'")
        self._gui_log(f"🏠 {username} 创建了聊天室 '{room_name}'", 'info')

    def _cmd_join_room(self, sock, args, username):
        """加入聊天室: /join 房间名"""
        room_name = args.strip()
        if not room_name:
            self._send_text(sock, "[系统] 用法: /join <房间名>")
            return

        with self.rooms_lock:
            if room_name not in self.rooms:
                self._send_text(sock, f"[系统] 聊天室 '{room_name}' 不存在")
                return

            # 先离开当前房间
            old_room = self.clients[sock].get('room')
            if old_room and old_room in self.rooms:
                self.rooms[old_room].discard(sock)
                if not self.rooms[old_room]:
                    del self.rooms[old_room]
                else:
                    self._room_broadcast(old_room, f"[房间] {username} 离开了聊天室")

            # 加入新房间
            self.rooms[room_name].add(sock)
            self.clients[sock]['room'] = room_name

        self._room_broadcast(room_name, f"[房间] {username} 加入了聊天室", exclude=sock)
        self._send_text(sock, f"[系统] 已加入 '{room_name}'（{len(self.rooms[room_name])}人）")

    def _cmd_leave_room(self, sock, args, username):
        """退出聊天室: /leave"""
        with self.rooms_lock:
            cur = self.clients[sock].get('room')
            if not cur:
                self._send_text(sock, "[系统] 你不在任何聊天室中")
                return
            if cur in self.rooms:
                self.rooms[cur].discard(sock)
                if not self.rooms[cur]:
                    del self.rooms[cur]
                else:
                    self._room_broadcast(cur, f"[房间] {username} 离开了聊天室")
            self.clients[sock]['room'] = None

        self._send_text(sock, f"[系统] 已退出聊天室 '{cur}'")

    def _cmd_room_chat(self, sock, args, username):
        """聊天室内发言: /room 消息"""
        msg = args.strip()
        if not msg:
            self._send_text(sock, "[系统] 用法: /room <消息>")
            return

        cur = self.clients[sock].get('room')
        if not cur:
            self._send_text(sock, "[系统] 你不在任何聊天室中，请先 /join")
            return

        self._room_broadcast(cur, f"[{cur}] {username}: {msg}", exclude=sock)
        print(f"[{cur}] {username}: {msg}")

    def _cmd_file(self, sock, args, username):
        """发起文件传输: /file 用户名"""
        target_name = args.strip()
        if not target_name:
            self._send_text(sock, "[系统] 用法: /file <用户名>")
            return

        target = self._find_client_by_name(target_name)
        if target is None:
            self._send_text(sock, f"[系统] 用户 '{target_name}' 不在线")
            return
        if target == sock:
            self._send_text(sock, "[系统] 不能给自己发文件")
            return

        # 通知客户端：文件传输已就绪
        self._send_text(sock, f"/FILE_READY|{target_name}|{id(target)}")

    # ==================== 文件传输 ====================

    def _is_file_packet(self, data):
        """检测是否为文件传输数据包"""
        return len(data) > 4 and data[4:4 + 5] == b'/FILE'

    def _handle_file_transfer(self, sender_socket, raw_data, sender_name):
        """
        处理文件传输中继
        协议: 4字节头部长度(BE) + 头部文本 + 文件二进制
        头部: /FILE|<target_id>|<filename>|<file_size>
        """
        try:
            header_len = struct.unpack('!I', raw_data[:4])[0]
            header = raw_data[4:4 + header_len].decode('utf-8')
            file_data = raw_data[4 + header_len:]

            # 解析: /FILE|<target_id>|<filename>|<file_size>
            parts = header.split('|')
            if len(parts) < 4:
                return

            target_id_str = parts[1]
            filename = parts[2]
            file_size = int(parts[3])

            # 查找目标客户端
            target_socket = None
            target_name = ""
            with self.clients_lock:
                for s, info in self.clients.items():
                    if str(id(s)) == target_id_str:
                        target_socket = s
                        target_name = info['username']
                        break

            if target_socket is None:
                self._send_text(sender_socket, "[系统] 目标用户已离线，发送失败")
                return

            # 中继文件到接收方
            recv_header = f"/FILE_RECV|{sender_name}|{filename}|{file_size}"
            recv_header_bytes = recv_header.encode('utf-8')
            recv_header_len = struct.pack('!I', len(recv_header_bytes))

            target_socket.sendall(recv_header_len + recv_header_bytes + file_data)

            self._send_text(sender_socket, f"[文件] 已发送 '{filename}' ({file_size}B) 给 {target_name}")
            self._send_text(target_socket, f"[文件] 收到来自 {sender_name} 的文件 '{filename}' ({file_size}B)")

            self._gui_log(f"📁 {sender_name} -> {target_name}: {filename} ({file_size}B)", 'info')
            print(f"[文件] {sender_name} -> {target_name}: {filename} ({file_size}B)")

        except Exception as e:
            print(f"[!] 文件传输错误: {e}")
            self._gui_log(f"文件传输错误: {e}", 'err')
            self._send_text(sender_socket, f"[系统] 文件传输失败: {e}")

    # ==================== 辅助方法 ====================

    def _find_client_by_name(self, username):
        """根据用户名查找客户端 socket"""
        with self.clients_lock:
            for sock, info in self.clients.items():
                if info['username'] == username:
                    return sock
        return None

    def _send_text(self, sock, message):
        """安全发送文本消息"""
        try:
            sock.sendall(message.encode('utf-8'))
        except Exception:
            pass

    def _broadcast(self, message, exclude=None):
        """广播消息给所有客户端（可排除某个）"""
        with self.clients_lock:
            for sock in list(self.clients.keys()):
                if sock != exclude:
                    self._send_text(sock, message)

    def _room_broadcast(self, room_name, message, exclude=None):
        """向聊天室成员广播"""
        with self.rooms_lock:
            if room_name not in self.rooms:
                return
            for member in self.rooms[room_name].copy():
                if member != exclude:
                    self._send_text(member, message)

    def _handle_disconnect(self, client_socket, username):
        """处理客户端断开连接"""
        if username:
            # 离开聊天室
            with self.clients_lock:
                if client_socket in self.clients:
                    room = self.clients[client_socket].get('room')
                    if room:
                        with self.rooms_lock:
                            if room in self.rooms:
                                self.rooms[room].discard(client_socket)
                                if not self.rooms[room]:
                                    del self.rooms[room]
                                else:
                                    self._room_broadcast(room, f"[房间] {username} 离开了聊天室")

                    del self.clients[client_socket]

            # 广播离线
            self._broadcast(f"[系统] {username} 离开了聊天室！")

            print(f"[-] {username} 下线 [{len(self.clients)}人在线]")
            self._gui_log(f"🔴 {username} 下线", 'conn')
            self._update_gui_users()
        try:
            client_socket.close()
        except Exception:
            pass


# ==================== 服务器 GUI 仪表盘 ====================

class ServerGUI:
    """Telegram 风格服务器 GUI 仪表盘"""
    FONT = 'Segoe UI'
    BG = '#17212b'
    HEADER = ['#1a3a5c', '#1d3d60', '#204064', '#234368', '#26466c']
    ACCENT = '#2ea6ff'

    def __init__(self):
        self.server = None
        self.running = False

        self.root = tk.Tk()
        self.root.title("TeleChat 服务器")
        self.root.geometry("750x580")
        self.root.minsize(600, 450)
        self.root.configure(bg=self.BG)
        try:
            self.root.attributes('-alpha', 0.98)
        except Exception:
            pass

        self._build_ui()

    def _gradient_header(self, parent, height=44, texts=None):
        """渐变标题栏"""
        c = tk.Canvas(parent, height=height, highlightthickness=0, bg=self.HEADER[0])
        c.pack(fill=tk.X)
        for i, color in enumerate(self.HEADER):
            y = i * (height // 5)
            c.create_rectangle(0, y, 999, y + height // 5 + 1, fill=color, outline='')
        if texts:
            c.create_text(14, height // 2, anchor='w', text=texts[0],
                          fill='white', font=(self.FONT, 12, 'bold'))
            if len(texts) > 1:
                c.create_text(736, height // 2, anchor='e', text=texts[1],
                              fill='#7eb8da', font=(self.FONT, 9))
        return c

    def _build_ui(self):
        # 标题栏
        self._gradient_header(self.root, 44, ("🖥 TeleChat 服务器", "未启动"))

        # 主内容区分左右
        main = tk.Frame(self.root, bg=self.BG)
        main.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

        # ===== 左：控制 + 日志 =====
        left = tk.Frame(main, bg=self.BG)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # 控制栏
        ctrl = tk.Frame(left, bg='#1c2a3a', height=44)
        ctrl.pack(fill=tk.X, pady=(0, 4))
        ctrl.pack_propagate(False)
        tk.Frame(ctrl, bg='#2d4154', height=1).pack(fill=tk.X)

        self.btn_start = tk.Button(
            ctrl, text="▶ 启动服务器", command=self._toggle_server,
            font=(self.FONT, 10), bg=self.ACCENT, fg='white',
            activebackground='#3cb4ff', relief=tk.FLAT, bd=0, padx=14, pady=5,
            cursor='hand2')
        self.btn_start.pack(side=tk.LEFT, padx=8, pady=4)

        self.lbl_port = tk.Label(
            ctrl, text="端口: 9999", font=(self.FONT, 9),
            bg='#1c2a3a', fg='#868e96')
        self.lbl_port.pack(side=tk.LEFT, padx=8)

        self.lbl_status = tk.Label(
            ctrl, text="💤 已停止", font=(self.FONT, 9),
            bg='#1c2a3a', fg='#ef5350')
        self.lbl_status.pack(side=tk.RIGHT, padx=10)

        # 日志区
        log_frame = tk.Frame(left, bg=self.BG)
        log_frame.pack(fill=tk.BOTH, expand=True)

        tk.Label(log_frame, text="服务器日志", font=(self.FONT, 9, 'bold'),
                 bg=self.BG, fg=self.ACCENT).pack(anchor=tk.W, pady=(0, 3))

        self.log_box = scrolledtext.ScrolledText(
            log_frame, wrap=tk.WORD, state='disabled',
            font=('Consolas', 10), bg='#0f0f0f', fg='#e9e9e9',
            relief=tk.FLAT, selectbackground='#2b5278')
        self.log_box.pack(fill=tk.BOTH, expand=True)

        self.log_box.tag_config('info', foreground='#e9e9e9')
        self.log_box.tag_config('ok', foreground='#4caf50')
        self.log_box.tag_config('warn', foreground='#ff9800')
        self.log_box.tag_config('err', foreground='#ef5350')
        self.log_box.tag_config('conn', foreground='#2ea6ff')

        # ===== 右：在线用户 =====
        right = tk.Frame(main, bg='#1c2a3a', width=200)
        right.pack(side=tk.RIGHT, fill=tk.Y, padx=(4, 0))
        right.pack_propagate(False)

        tk.Label(right, text="👥 在线用户", font=(self.FONT, 9, 'bold'),
                 bg='#1c2a3a', fg=self.ACCENT).pack(pady=(8, 4))

        self.online_count = tk.Label(right, text="0 人在线", font=(self.FONT, 8),
                                     bg='#1c2a3a', fg='#4caf50')
        self.online_count.pack()

        self.users_listbox = tk.Listbox(
            right, font=(self.FONT, 9), bg='#0f0f0f', fg='#e9e9e9',
            relief=tk.FLAT, selectbackground=self.ACCENT,
            selectforeground='white', activestyle='none'
        )
        self.users_listbox.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        # 聊天室信息
        tk.Label(right, text="🏠 聊天室", font=(self.FONT, 9, 'bold'),
                 bg='#1c2a3a', fg='#4caf50').pack(pady=(4, 2))
        self.rooms_label = tk.Label(right, text="无活跃房间", font=(self.FONT, 8),
                                    bg='#1c2a3a', fg='#868e96')
        self.rooms_label.pack(pady=(0, 6))

        # 状态栏
        self.status_bar = tk.Label(
            self.root, text="就绪 - 点击「启动服务器」开始", anchor=tk.W,
            bg='#0f0f0f', fg='#868e96', font=(self.FONT, 8), padx=14, pady=4
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def log(self, msg, tag='info'):
        """线程安全日志"""
        def _do():
            self.log_box.config(state='normal')
            import time as _t
            ts = _t.strftime('%H:%M:%S')
            self.log_box.insert(tk.END, f'[{ts}] {msg}\n', tag)
            self.log_box.see(tk.END)
            self.log_box.config(state='disabled')
        if threading.current_thread() is threading.main_thread():
            _do()
        else:
            self.root.after(0, _do)

    def _toggle_server(self):
        if not self.running:
            self._start()
        else:
            self._stop()

    def _start(self):
        self.server = ChatServer()
        self.server._gui = self
        self.running = True
        self.btn_start.config(text='⏹ 停止服务器', bg='#ef5350')
        self.lbl_status.config(text='🟢 运行中', fg='#4caf50')
        self.status_bar.config(text='服务器正在监听端口 9999...')

        def _run():
            try:
                self.server.start()
            except Exception as e:
                self.log(f'服务器错误: {e}', 'err')

        threading.Thread(target=_run, daemon=True).start()
        self.log('🟢 服务器已启动', 'ok')
        self.log(f'  监听 0.0.0.0:9999', 'info')

    def _stop(self):
        if self.server:
            self.server.running = False
            if self.server.server_socket:
                try:
                    self.server.server_socket.close()
                except Exception:
                    pass
            self.server = None
        self.running = False
        self.btn_start.config(text='▶ 启动服务器', bg=self.ACCENT)
        self.lbl_status.config(text='💤 已停止', fg='#ef5350')
        self.status_bar.config(text='服务器已停止')
        self.log('🔴 服务器已停止', 'err')

    def _on_close(self):
        self._stop()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


# ==================== 入口 ====================

if __name__ == '__main__':
    if '--gui' in sys.argv or getattr(sys, 'frozen', False):
        ServerGUI().run()
    else:
        server = ChatServer()
        server.start()
