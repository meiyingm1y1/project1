#!/bin/bash
# 生成模拟攻击日志 - 用于溯源取证训练
set -e

echo "[*] 生成模拟攻击日志..."

# 1. 伪造 SSH 登录日志
echo "[*] 伪造 SSH 登录日志..."
for i in $(seq 1 50); do
    IP="10.0.${i}.${i % 255}"
    echo "Failed password for root from ${IP} port 22 ssh2" >> /var/log/auth.log 2>/dev/null || true
done

# 特殊攻击 IP
ATTACK_IPS=("185.220.101.1" "91.121.87.1" "5.188.62.1")
for ip in "${ATTACK_IPS[@]}"; do
    echo "Accepted password for root from ${ip} port 22 ssh2" >> /var/log/auth.log 2>/dev/null || true
    echo "session opened for user root by (uid=0)" >> /var/log/auth.log 2>/dev/null || true
done

# 2. 伪造 Web 日志
echo "[*] 伪造 Web 服务器日志..."
mkdir -p /var/log/apache2
cat > /var/log/apache2/access.log << 'WEBLOG'
192.168.1.1 - - [01/Jan/2024:00:00:01 +0000] "GET / HTTP/1.1" 200 1234
185.220.101.1 - - [01/Jan/2024:00:01:15 +0000] "GET /index.php?cmd=id HTTP/1.1" 200 567
185.220.101.1 - - [01/Jan/2024:00:01:20 +0000] "GET /index.php?cmd=cat%20/etc/passwd HTTP/1.1" 200 890
185.220.101.1 - - [01/Jan/2024:00:01:25 +0000] "POST /wp-admin/admin-ajax.php HTTP/1.1" 200 123
185.220.101.1 - - [01/Jan/2024:00:02:00 +0000] "GET /shell.php HTTP/1.1" 200 456
WEBLOG

# 3. 伪造系统日志
echo "[*] 伪造系统日志..."
logger -p auth.info "User root logged in from 185.220.101.1"
logger -p auth.warn "Failed authentication attempt from 91.121.87.1"
logger -p daemon.info "Service apache2 restarted by unknown user"

# 4. 创建可疑文件
echo "[*] 创建可疑文件..."
echo "ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABAQ..." > /root/.ssh/authorized_keys 2>/dev/null || true
mkdir -p /root/.backup
echo "Database backup: user=admin password=secret123" > /root/.backup/db_credentials.txt

# 5. 修改访问时间
echo "[*] 修改文件时间戳..."
touch -t 202401010100 /root/.ssh/authorized_keys 2>/dev/null || true
touch -t 202401010200 /root/.backup/db_credentials.txt 2>/dev/null || true

echo "[+] 攻击日志生成完成."