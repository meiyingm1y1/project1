#!/bin/bash
# 训练沙箱入口脚本
set -e

echo "========================================"
echo " Linux 安全训练沙箱启动中..."
echo "========================================"

# 配置 SSH
mkdir -p /var/run/sshd

# 启动 SSH 服务
/usr/sbin/sshd

# 应用漏洞场景
echo "[*] 应用漏洞场景配置..."
bash /scripts/setup_vulnerabilities.sh
bash /scripts/inject_malware.sh
bash /scripts/generate_logs.sh

# 启动监控
echo "[*] 启动系统监控..."
service auditd start 2>/dev/null || true

echo "[*] 沙箱就绪，等待连接..."
echo "    SSH: root@localhost (密码: training123)"
echo "========================================"

# 保持容器运行
tail -f /dev/null