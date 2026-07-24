#!/bin/bash
# 设置系统漏洞场景 - 模拟被入侵的服务器
set -e

echo "[*] 设置漏洞场景..."

# 1. 创建 SUID 提权文件
echo "[*] 设置 SUID 提权文件..."
cp /usr/bin/cp /usr/local/bin/.hidden_cp
chmod u+s /usr/local/bin/.hidden_cp

# 2. 创建异常权限文件
echo "[*] 创建异常权限文件..."
touch /tmp/rootkit.sh
chmod 777 /tmp/rootkit.sh
echo '#!/bin/bash
echo "Rootkit simulation - SUID file found"' > /tmp/rootkit.sh

# 3. 创建后门账户
echo "[*] 创建后门账户..."
if ! id -u backdoor 2>/dev/null; then
    useradd -M -s /bin/bash backdoor 2>/dev/null || true
    echo 'backdoor:backdoor_pass' | chpasswd 2>/dev/null || true
fi
echo 'backdoor:x:1005:1005::/home/backdoor:/bin/bash' >> /etc/passwd 2>/dev/null || true

# 4. 修改系统文件
echo "[*] 修改系统文件..."
chmod 777 /etc/passwd 2>/dev/null || true

# 5. 创建计划任务后门
echo "[*] 创建计划任务..."
echo "*/15 * * * * root /tmp/.malware.sh" >> /etc/crontab 2>/dev/null || true

# 6. 创建异常网络服务监听
echo "[*] 创建模拟后门端口..."
nohup nc -l -p 4444 -k 2>/dev/null &
nohup nc -l -p 1337 -k 2>/dev/null &

echo "[+] 漏洞场景设置完成."