# 各场景下触发 NPC 对话与事件推进的命令顺序说明

## 目录

- [1. 概述](#1-概述)
- [2. NPC 类型与触发机制](#2-npc-类型与触发机制)
- [3. Web 服务器被黑事件](#3-web-服务器被黑事件)
- [4. 勒索软件攻击事件](#4-勒索软件攻击事件)
- [5. 数据泄露事件](#5-数据泄露事件)
- [6. 通用命令参考](#6-通用命令参考)

---

## 1. 概述

本系统基于**有限状态机（FSM）**驱动剧情发展，学员通过执行 Linux 命令来推进场景进度。当满足特定条件时，会触发 NPC 对话或事件升级。

### 核心机制

| 机制 | 说明 |
|------|------|
| **场景转换** | 基于命令模式匹配自动判断完成度 |
| **NPC 触发** | 三种触发器：`on_enter`、`timer:Xmin`、`idle:Xmin` |
| **危机升级** | 未能在限定时间内完成关键步骤将进入危机场景 |

### 场景流程图

```
SCENE_INTRO → SCENE_INSPECT → SCENE_FORENSICS → SCENE_HARDENING → SCENE_REPORT → SCENE_COMPLETE
                    ↓                ↓                   ↓
                 (失败)           (失败)              (失败)
                    ↓                ↓                   ↓
              ─────→ SCENE_CRISIS ────────────────────→ SCENE_REPORT
```

---

## 2. NPC 类型与触发机制

### 2.1 NPC 角色列表

| NPC 类型 | 角色 | 触发条件 | 作用 |
|----------|------|----------|------|
| **leader** | 王主管 | 场景进入、定时器 | 施加时间压力、给出方向性指导 |
| **colleague** | 张工程师 | 场景进入、空闲超时 | 提供技术线索和协助 |
| **media** | 李记者 | 场景进入（危机时） | 增加外部舆论压力 |

### 2.2 触发器类型

| 触发器 | 格式 | 说明 | 示例 |
|--------|------|------|------|
| `on_enter` | 固定值 | 进入场景时立即触发 | `{"trigger": "on_enter", "message": "intro_pressure"}` |
| `timer:Xmin` | 定时器 | 场景开始后 X 分钟触发 | `{"trigger": "timer:30min", "message": "hurry_up"}` |
| `idle:Xmin` | 空闲计时 | 学员 X 分钟无操作时触发 | `{"trigger": "idle:5min", "message": "hint_inspect"}` |

---

## 3. Web 服务器被黑事件

**场景 ID**: `webserver_hack`  
**难度**: medium  
**总时长**: 120 分钟

### 3.1 场景流程与命令顺序

#### 阶段 1: SCENE_INTRO（场景导入）

| 项目 | 内容 |
|------|------|
| **时长限制** | 5 分钟 |
| **NPC 触发** | leader - `on_enter` - "intro_pressure" |

**预期 NPC 对话**：
- 王主管施压：强调时间紧迫，要求尽快完成应急处置

**无需执行命令**，系统自动进入下一阶段。

---

#### 阶段 2: SCENE_INSPECT（系统安全排查）

| 项目 | 内容 |
|------|------|
| **时长限制** | 45 分钟 |
| **NPC 触发** | leader - `timer:30min` - "hurry_up" |
| **NPC 触发** | colleague - `idle:5min` - "hint_inspect" |

**必须执行的命令**（至少匹配 3 条）：

```bash
# 1. 排查 SUID 提权文件（必须）
find / -perm -4000

# 2. 查看异常进程（必须）
ps -aux

# 3. 检查用户账户（必须）
cat /etc/passwd

# 4. 查看监听端口（必须）
ss -tlnp
```

**命令执行顺序建议**：

```bash
# 第一步：查看进程
ps -aux

# 第二步：检查异常端口
ss -tlnp

# 第三步：排查 SUID 文件
find / -perm -4000

# 第四步：审计用户账户
cat /etc/passwd
```

**推进条件**：匹配至少 3 个命令模式后自动进入 SCENE_FORENSICS

**失败条件**：超时或未满足命令要求 → 进入 SCENE_CRISIS

---

#### 阶段 3: SCENE_FORENSICS（安全溯源取证）

| 项目 | 内容 |
|------|------|
| **时长限制** | 35 分钟 |
| **NPC 触发** | colleague - `on_enter` - "forensics_guidance" |

**预期 NPC 对话**：
- 张工程师提供取证方向指导

**必须执行的命令**（至少匹配 2 条）：

```bash
# 1. 查看 SSH 日志（必须）
journalctl -u sshd

# 2. 检查用户信息（必须）
cat /etc/passwd

# 3. 文件完整性检查
rpm -Va

# 4. 查看最近登录
last
```

**命令执行顺序建议**：

```bash
# 第一步：查看最近登录记录
last

# 第二步：分析认证日志
cat /var/log/auth.log

# 第三步：检查 SSH 日志
journalctl -u sshd

# 第四步：审计用户账户
cat /etc/passwd
```

**推进条件**：匹配至少 2 个命令模式后自动进入 SCENE_HARDENING

**失败条件**：超时或未满足命令要求 → 进入 SCENE_CRISIS

---

#### 阶段 4: SCENE_HARDENING（系统安全加固）

| 项目 | 内容 |
|------|------|
| **时长限制** | 30 分钟 |
| **NPC 触发** | leader - `timer:15min` - "final_push" |

**预期 NPC 对话**：
- 王主管最后冲刺催促

**必须执行的命令**（至少匹配 2 条）：

```bash
# 1. 配置防火墙（必须）
iptables -L -n
# 或
firewalld 相关命令

# 2. 检查 SELinux 状态（必须）
getenforce
sestatus
# 或
selinux 相关命令

# 3. 移除 SUID 权限
chmod u-s <文件名>

# 4. 删除/禁用后门账户
userdel <用户名>
```

**命令执行顺序建议**：

```bash
# 第一步：检查 SELinux 状态
getenforce
sestatus

# 第二步：配置防火墙规则
iptables -A INPUT -p tcp --dport 80 -j ACCEPT
iptables -A INPUT -j DROP

# 第三步：移除可疑 SUID 文件
chmod u-s /tmp/suspicious_suid_file

# 第四步：删除后门账户
userdel backdoor_user
```

**推进条件**：匹配至少 2 个命令模式后自动进入 SCENE_REPORT

**失败条件**：超时或未满足命令要求 → 进入 SCENE_CRISIS

---

#### 阶段 5: SCENE_CRISIS（危机处理）

> **仅在之前阶段失败时进入**

| 项目 | 内容 |
|------|------|
| **时长限制** | 20 分钟 |
| **NPC 触发** | media - `on_enter` - "crisis_report" |
| **NPC 触发** | leader - `on_enter` - "crisis_anger" |

**预期 NPC 对话**：
- 李记者发布危机报道
- 王主管愤怒批评

**推进条件**：执行 containment 操作后进入 SCENE_REPORT

---

#### 阶段 6: SCENE_REPORT（报告总结）

| 项目 | 内容 |
|------|------|
| **时长限制** | 5 分钟 |
| **NPC 触发** | 无 |

**推进条件**：完成报告生成 → SCENE_COMPLETE

---

## 4. 勒索软件攻击事件

**场景 ID**: `ransomware`  
**难度**: medium  
**总时长**: 125 分钟

### 4.1 场景流程与命令顺序

#### 阶段 1: SCENE_INTRO（场景导入 - 勒索软件告警）

| 项目 | 内容 |
|------|------|
| **时长限制** | 5 分钟 |
| **NPC 触发** | leader - `on_enter` - "ransomware_intro" |

---

#### 阶段 2: SCENE_INSPECT（感染范围评估）

| 项目 | 内容 |
|------|------|
| **时长限制** | 40 分钟 |
| **NPC 触发** | colleague - `on_enter` - "ransomware_inspect_hint" |
| **NPC 触发** | leader - `timer:20min` - "ransomware_urgency" |

**预期 NPC 对话**：
- 张工程师提供勒索软件排查提示
- 王主管强调紧急性

**命令要求**：同 Web 服务器场景的 SCENE_INSPECT

---

#### 阶段 3: SCENE_FORENSICS（勒索软件溯源）

| 项目 | 内容 |
|------|------|
| **时长限制** | 30 分钟 |
| **NPC 触发** | 无 |

**命令要求**：同 Web 服务器场景的 SCENE_FORENSICS

---

#### 阶段 4: SCENE_HARDENING（系统恢复与加固）

| 项目 | 内容 |
|------|------|
| **时长限制** | 30 分钟 |
| **NPC 触发** | media - `on_enter` - "ransomware_media" |

**预期 NPC 对话**：
- 李记者发布勒索软件报道

**命令要求**：同 Web 服务器场景的 SCENE_HARDENING

---

#### 阶段 5: SCENE_CRISIS（数据泄露危机）

> **仅在之前阶段失败时进入**

| 项目 | 内容 |
|------|------|
| **时长限制** | 20 分钟 |
| **NPC 触发** | media - `on_enter` - "data_leak_report" |
| **NPC 触发** | leader - `on_enter` - "crisis_anger" |

---

## 5. 数据泄露事件

**场景 ID**: `data_breach`  
**难度**: medium  
**总时长**: 130 分钟

### 5.1 场景流程与命令顺序

#### 阶段 1: SCENE_INTRO（场景导入 - 数据泄露告警）

| 项目 | 内容 |
|------|------|
| **时长限制** | 5 分钟 |
| **NPC 触发** | leader - `on_enter` - "breach_intro" |
| **NPC 触发** | media - `on_enter` - "breach_media" |

**预期 NPC 对话**：
- 王主管下达调查任务
- 李记者发布泄露报道

---

#### 阶段 2: SCENE_INSPECT（泄露源排查）

| 项目 | 内容 |
|------|------|
| **时长限制** | 40 分钟 |
| **NPC 触发** | colleague - `on_enter` - "breach_inspect_hint" |

**预期 NPC 对话**：
- 张工程师提供泄露源排查提示

**命令要求**：同 Web 服务器场景的 SCENE_INSPECT

---

#### 阶段 3: SCENE_FORENSICS（数据泄露取证）

| 项目 | 内容 |
|------|------|
| **时长限制** | 30 分钟 |
| **NPC 触发** | 无 |

**命令要求**：同 Web 服务器场景的 SCENE_FORENSICS

---

#### 阶段 4: SCENE_HARDENING（数据安全加固）

| 项目 | 内容 |
|------|------|
| **时长限制** | 30 分钟 |
| **NPC 触发** | leader - `timer:15min` - "final_push" |

**命令要求**：同 Web 服务器场景的 SCENE_HARDENING

---

#### 阶段 5: SCENE_CRISIS（数据泄露危机升级）

> **仅在之前阶段失败时进入**

| 项目 | 内容 |
|------|------|
| **时长限制** | 25 分钟 |
| **NPC 触发** | leader - `on_enter` - "crisis_anger" |
| **NPC 触发** | media - `on_enter` - "crisis_report" |

---

## 6. 通用命令参考

### 6.1 命令模式匹配规则

系统使用正则表达式匹配命令，以下是各场景的关键命令模式：

#### SCENE_INSPECT 匹配模式

| 模式 | 正则表达式 | 对应命令示例 |
|------|-----------|-------------|
| SUID 排查 | `find\s+/.*-perm\s+-?4000` | `find / -perm -4000` |
| 进程排查 | `ps\s+(-aux|aux|ef)` | `ps -aux` |
| 登录日志 | `lastb?\b` | `last`, `lastb` |
| 网络端口 | `ss\s+(-tlnp|-tulnp)` | `ss -tlnp` |

#### SCENE_FORENSICS 匹配模式

| 模式 | 正则表达式 | 对应命令示例 |
|------|-----------|-------------|
| SSH 日志 | `journalctl.*sshd` | `journalctl -u sshd` |
| 用户审计 | `cat\s+/etc/passwd` | `cat /etc/passwd` |
| 文件完整性 | `rpm\s+-Va` | `rpm -Va` |
| 审计框架 | `auditctl\|auditd` | `auditctl -l` |

#### SCENE_HARDENING 匹配模式

| 模式 | 正则表达式 | 对应命令示例 |
|------|-----------|-------------|
| 防火墙 | `iptables\|firewalld` | `iptables -L` |
| SELinux | `semanage\|selinux\|setenforce\|getenforce\|sestatus` | `getenforce` |
| 移除 SUID | `chmod\s+[ug]-s` | `chmod u-s /path/to/file` |
| 用户管理 | `usermod\s+-[a-z]` | `usermod -L username` |

### 6.2 常用安全排查命令速查

```bash
# ===== 系统信息 =====
uname -a          # 内核版本
hostname           # 主机名
whoami             # 当前用户

# ===== 进程管理 =====
ps -aux            # 查看所有进程
top                # 实时进程监控
kill <PID>         # 终止进程

# ===== 网络连接 =====
ss -tlnp           # 查看监听端口
ss -tnp            # 查看活跃连接
netstat -an        # 所有网络连接

# ===== 文件安全 =====
find / -perm -4000 # 查找 SUID 文件
find / -perm -2000 # 查找 SGID 文件
ls -la /tmp        # 查看 tmp 目录

# ===== 用户审计 =====
cat /etc/passwd    # 查看所有用户
cat /etc/shadow    # 查看密码哈希（需 root）
last               # 最近登录
lastb              # 失败登录

# ===== 日志分析 =====
journalctl -u sshd # SSH 日志
cat /var/log/auth.log  # 认证日志
cat /var/log/syslog      # 系统日志

# ===== 安全加固 =====
getenforce         # 检查 SELinux 状态
iptables -L -n     # 查看防火墙规则
systemctl status firewalld  # 防火墙状态
```

### 6.3 避免进入危机的技巧

1. **及时响应 NPC 提示**：colleague 的空闲触发会在 5 分钟无操作后提供线索
2. **按顺序执行命令**：先排查（inspect），再取证（forensics），最后加固（hardening）
3. **确保覆盖关键命令**：每个场景都有最低命令匹配数量要求
4. **注意时间管理**：leader 的定时器触发会在关键时刻施压

---

## 附录 A：场景配置结构

```yaml
scenes:
  SCENE_NAME:
    name: "场景名称"
    description: "场景描述"
    timeout_minutes: 30           # 场景限时
    transitions:
      success: "NEXT_SCENE"       # 成功时跳转
      fail: "SCENE_CRISIS"        # 失败时跳转
    npc_triggers:                 # NPC 触发器列表
      - npc: "leader"             # NPC 类型
        trigger: "on_enter"       # 触发条件
        message: "key"            # 消息键
    checkpoints:                  # 关键命令检查点
      - "command_pattern"
```

## 附录 B：NPC 触发器完整列表

| 场景 | NPC | 触发器 | 消息键 |
|------|-----|--------|--------|
| SCENE_INTRO | leader | on_enter | intro_pressure / ransomware_intro / breach_intro |
| SCENE_INSPECT | leader | timer:30min | hurry_up / ransomware_urgency |
| SCENE_INSPECT | colleague | idle:5min | hint_inspect / ransomware_inspect_hint / breach_inspect_hint |
| SCENE_INSPECT | colleague | on_enter | forensics_guidance / ransomware_inspect_hint |
| SCENE_FORENSICS | colleague | on_enter | forensics_guidance |
| SCENE_HARDENING | leader | timer:15min | final_push / ransomware_media |
| SCENE_CRISIS | media | on_enter | crisis_report / data_leak_report |
| SCENE_CRISIS | leader | on_enter | crisis_anger |

---

*文档生成时间：2026-07-18*
*系统版本：Agnes-2.0-Flash Training Platform v1.0*