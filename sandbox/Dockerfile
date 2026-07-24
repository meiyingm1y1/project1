# Linux 安全训练沙箱镜像
FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Asia/Shanghai

# 安装基础工具
RUN apt-get update && apt-get install -y --no-install-recommends \
    openssh-server \
    sudo \
    curl \
    wget \
    net-tools \
    iproute2 \
    iptables \
    lsof \
    strace \
    auditd \
    selinux-utils \
    policycoreutils \
    setools \
    firewalld \
    nmap \
    tcpdump \
    vim \
    nano \
    less \
    findutils \
    procps \
    psmisc \
    && rm -rf /var/lib/apt/lists/*

# 配置 SSH
RUN mkdir -p /var/run/sshd && \
    echo 'root:training123' | chpasswd && \
    sed -i 's/#PermitRootLogin prohibit-password/PermitRootLogin yes/' /etc/ssh/sshd_config && \
    sed -i 's/#PasswordAuthentication yes/PasswordAuthentication yes/' /etc/ssh/sshd_config

# 创建模拟用户
RUN useradd -m -s /bin/bash analyst && \
    echo 'analyst:analyst123' | chpasswd && \
    useradd -m -s /bin/bash hacker && \
    echo 'hacker:hacker123' | chpasswd

# 创建模拟目录结构
RUN mkdir -p /var/www/html /opt/backup /var/log/apache2 /scripts

# 模拟恶意文件
RUN echo "#!/bin/bash\necho 'Malicious process simulation'" > /tmp/.malware.sh && \
    chmod +x /tmp/.malware.sh && \
    echo "hacker:x:1002:1002::/home/hacker:/bin/bash" >> /etc/passwd && \
    echo "backup:x:1003:1003::/home/backup:/bin/bash" >> /etc/passwd

# 设置 SUID 提权文件
RUN chmod u+s /usr/bin/find && \
    chmod u+s /usr/bin/base64

# 创建模拟后门用户
RUN useradd -M -s /bin/nologin sysbackup && \
    echo 'sysbackup:$6$xyz$backup_password_hash_placeholder' | chpasswd -e 2>/dev/null || true

# 复制初始化脚本
COPY scripts/setup_vulnerabilities.sh /scripts/setup_vulnerabilities.sh
COPY scripts/inject_malware.sh /scripts/inject_malware.sh
COPY scripts/generate_logs.sh /scripts/generate_logs.sh

RUN chmod +x /scripts/*.sh

# 暴露端口
EXPOSE 22

# 启动脚本
COPY scripts/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]