# 💬 局域网即时聊天系统

> 计算机网络综合实验 —— 基于 Socket 通信的多人即时聊天应用

---

## 📖 项目简介

本项目是一个基于 **TCP Socket 通信** 的局域网即时聊天系统，支持多人在线聊天、私聊、聊天室、文件传输和表情包等功能。采用 **增量式开发**，分四个步骤逐步迭代，最终整合为完整的图形化聊天工具。

| 特性 | 说明 |
|------|------|
| 🖥️ **图形界面** | 基于 tkinter 的深色主题 GUI，美观易用 |
| 🔗 **Socket 通信** | 基于 TCP 协议，支持局域网多机互联 |
| 🧵 **多线程并发** | 每个客户端独立线程处理，互不干扰 |
| 🔒 **线程安全** | 使用 `threading.Lock()` 保护共享数据结构 |
| 💬 **公共聊天** | 消息实时广播给所有在线用户 |
| 📩 **私聊** | `/pm` 命令实现一对一私密对话 |
| 🏠 **聊天室** | 创建/加入/退出房间，房间内独立聊天 |
| 📁 **文件传输** | 支持二进制文件发送与接收（自定义协议） |
| 😀 **表情包** | 内置 24 种 emoji 表情快捷发送 |
| 📦 **一键打包** | PyInstaller 打包为独立 .exe，无需安装 Python |

---

## 🗂️ 项目结构

```
大作业2/
├── 📄 综合实验 socket通信编程.docx    ← 实验文档
├── 📄 README.md                        ← 本文件
│
├── 📁 step1/   步骤一：基础 TCP Echo 服务器
│   ├── server0.py    多线程 Echo 回显
│   └── client0.py    发送消息 / 接收回显
│
├── 📁 step2/   步骤二：多人聊天室（基础版）
│   ├── server1.py    多客户端广播 / 上下线通知
│   └── client1.py    用户名登录 / 收发线程分离
│
├── 📁 step3/   步骤三：增强版聊天系统
│   ├── server2.py    私聊 / 聊天室 / 命令解析
│   └── client2.py    命令交互 / 房间管理
│
├── 📁 step4/   步骤四：图形聊天工具
│   ├── server3.py    含文件传输中继
│   └── client3.py    tkinter GUI / 文件 / 表情
│
└── 📁 chat_app/   ⭐ 整合版（推荐使用）
    ├── config.py      统一配置（端口/主题/表情/帮助）
    ├── server.py      全功能服务器
    ├── client.py      全功能 GUI 客户端
    ├── launcher.py    图形启动菜单
    ├── run.py         命令行启动器
    ├── build_exe.bat  PyInstaller 打包脚本
    │
    ├── 🚀 启动聊天系统.bat    批处理菜单
    ├── 🚀 启动服务器.bat      直接启动服务器
    ├── 🚀 启动客户端.bat      直接启动客户端
    │
    ├── 📁 downloads/          接收文件保存目录（自动创建）
    ├── 📁 dist/               PyInstaller 构建输出
    └── 📁 release/            📦 可分发的软件包
        └── 聊天系统/           双击即可使用！
            ├── 聊天系统启动菜单.exe  图形启动菜单
            ├── 聊天服务器.exe        服务器程序
            ├── 聊天客户端.exe        客户端程序
            └── 使用说明.txt          使用指南
```

---

## 🚀 快速开始

### 🪟 Windows

**方式一：双击 EXE（推荐，无需 Python）**

```
release/聊天系统/聊天系统启动菜单.exe → 选择启动模式
```

**方式二：双击批处理脚本**

```
启动聊天系统.bat → 选择菜单
```

**方式三：命令行运行 Python 脚本**

```powershell
cd chat_app
python server.py      # 启动服务器
python client.py      # 启动客户端（新终端）
python run.py server  # 或使用启动器
python run.py client
```

### 🍎 macOS

> macOS 自带 Python 3，无需额外安装。首次使用需给脚本添加执行权限。

```bash
# 首次使用：进入目录，添加执行权限
cd chat_app
chmod +x *.command
```

**方式一：双击 .command 脚本**

```
双击「图形启动菜单.command」→ GUI 菜单（推荐）
双击「启动聊天系统.command」→ 终端菜单
双击「启动服务器.command」 → 直接启动服务器
双击「启动客户端.command」 → 直接启动客户端
```

**方式二：终端运行**

```bash
cd chat_app
python3 server.py        # 启动服务器
python3 client.py        # 启动客户端
python3 launcher.py      # 图形启动菜单
```

> ⚠️ 如果提示 `tkinter` 不可用，请安装：`brew install python-tk@3`">\n### 跨机器使用
```

### 跨机器使用

1. 在服务器电脑上启动服务器
2. 客户端启动时，将登录界面的服务器地址改为**服务器的局域网 IP**
3. 输入用户名，即可开始聊天

---

## ⌨️ 命令参考

| 命令 | 格式 | 功能 |
|------|------|------|
| **公共聊天** | 直接打字 | 消息广播给所有在线用户 |
| **私聊** | `/pm 用户名 消息` | 一对一私密聊天 |
| **创建聊天室** | `/create 房间名` | 创建新聊天室 |
| **加入聊天室** | `/join 房间名` | 加入已有聊天室 |
| **退出聊天室** | `/leave` | 离开当前聊天室 |
| **房间发言** | `/room 消息` | 在聊天室内发言 |
| **发送文件** | `/file 用户名` | 选择文件发送 |
| **在线用户** | `/list` | 查看在线用户和聊天室 |
| **帮助** | `/help` | 显示命令帮助 |
| **退出** | `/quit` | 断开连接 |

### 工具栏按钮

| 按钮 | 功能 |
|------|------|
| 😀 表情 | 打开表情选择面板（24种表情） |
| 📁 发文件 | 发送文件给指定用户 |
| 👥 在线用户 | 刷新在线用户列表 |
| ❓ 帮助 | 显示命令帮助窗口 |
| 🗑 清屏 | 清除聊天记录 |

---

## 🏗️ 技术架构

```mermaid
graph TB
    subgraph 服务器端
        S[ChatServer]
        TM[线程管理器]
        CL[clients 字典<br/>socket → 用户信息]
        RM[rooms 字典<br/>房间名 → 成员集合]
        LK[线程锁 Lock]
        CH[命令处理器<br/>/pm /create /join 等]
        FT[文件中继器]
    end

    subgraph 客户端A
        CA_GUI[tkinter GUI]
        CA_SEND[发送线程]
        CA_RECV[接收线程]
    end

    subgraph 客户端B
        CB_GUI[tkinter GUI]
        CB_SEND[发送线程]
        CB_RECV[接收线程]
    end

    CA_GUI <-->|TCP Socket| S
    CB_GUI <-->|TCP Socket| S
    S --> TM
    TM --> CL
    TM --> RM
    CL --> LK
    RM --> LK
    TM --> CH
    TM --> FT
```

### 通信协议

```
┌─────────────────────────────────────────────┐
│  文本消息:  UTF-8 编码的纯文本               │
│  命令:      /command args...                 │
│  文件传输:  4字节头部长 + 头部文本 + 二进制   │
│             ├─ header_len (4B, BE)           │
│             ├─ /FILE|target|name|size        │
│             └─ binary data                   │
└─────────────────────────────────────────────┘
```

### 线程模型

```
主线程                    工作线程池
  │                         │
  ├─ accept() 循环 ─────────┤
  │  每 accept 一个客户端    │
  │  创建一个新线程          ├─ Thread-1: 处理客户端A
  │                         ├─ Thread-2: 处理客户端B
  │                         ├─ Thread-3: 处理客户端C
  │                         └─ ...（最多50个）
  │
客户端接收线程
  ├─ 持续 recv()
  └─ 通过 root.after() 安全更新 GUI
```

---

## 📊 实验步骤对照

| 步骤 | 文件夹 | 核心知识点 | 新增功能 |
|------|--------|------------|----------|
| 步骤一 | `step1/` | Socket 创建/绑定/监听/连接/收发/关闭 | Echo 回显、多线程 |
| 步骤二 | `step2/` | 多客户端并发、消息广播 | 用户名登录、上下线通知、broadcast() |
| 步骤三 | `step3/` | 命令解析、状态管理、线程锁 | 私聊、聊天室、/list、handle_command() |
| 步骤四 | `step4/` | GUI 编程、文件传输 | tkinter 界面、文件传输、表情包 |
| **整合版** | `chat_app/` | 全功能整合 | 统一架构、一键打包 |

### 实验思考题

| 思考题 | 答案要点 |
|--------|----------|
| 为什么需要多线程？ | 单线程下服务器一次只能处理一个客户端（阻塞式 accept/recv），其他客户端必须等待。多线程使每个客户端独立处理，实现真正并发。 |
| 如何避免客户端崩溃导致服务器异常？ | 使用 try-except 捕获单个客户端异常；客户端数据与处理逻辑隔离；守护线程（daemon=True）自动回收。 |
| 全局广播 vs 聊天室广播的区别？ | 全局广播面向所有在线用户（遍历 clients 字典）；聊天室广播仅面向房间成员（遍历 rooms[room_name] 集合），需额外维护房间成员关系。 |
| GUI 与控制台客户端在 Socket 上的不同？ | Socket 通信本身无区别。区别在于：GUI 需要将接收线程的数据通过线程安全机制（after()）更新 UI；控制台直接 print 即可。 |

---

## 🔧 开发环境

| 项目 | 版本/说明 |
|------|-----------|
| 编程语言 | Python 3.8+ |
| GUI 框架 | tkinter（Python 内置） |
| 网络库 | socket（Python 内置） |
| 多线程 | threading（Python 内置） |
| 打包工具 | PyInstaller 6.x（Windows） |
| 运行平台 | 🪟 Windows 7/8/10/11 · 🍎 macOS 11+ · 🐧 Linux |

## 🍎 macOS 特别说明

| 事项 | 说明 |
|------|------|
| Python | macOS 自带 Python 3，终端使用 `python3` 命令 |
| tkinter | 如提示 `No module named _tkinter`，运行 `brew install python-tk@3` |
| 脚本权限 | 首次使用需 `chmod +x *.command` 赋予执行权限 |
| 防火墙 | 首次运行服务器时系统可能弹窗询问网络权限，请允许 |

---

## 📋 提交清单

对照实验要求，本项目提交内容包括：

- [x] 四个递进步骤的独立源代码（`step1/` ~ `step4/`）
- [x] 整合版全功能程序（`chat_app/`）
- [x] 可一键启动的打包软件（`release/`）
- [x] 实验文档（`综合实验 socket通信编程.docx`）
- [x] AI 交互记录（本对话）
- [x] README 说明文档（本文件）

---

## 📝 许可证

本项目为计算机网络课程实验作业，仅供学习参考。

---

*Made with ❤️ for Computer Networks Lab*
