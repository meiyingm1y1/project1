"""Docker 容器管理服务（无 Docker 时的模拟版本）"""
from typing import Optional
from app.config import settings


class DockerManager:
    """Docker 容器管理（支持模拟模式）"""

    def __init__(self):
        self.enabled = settings.DOCKER_ENABLED
        self._containers: dict[str, dict] = {}

    def create_training_container(self, session_id: str) -> tuple[str, int]:
        """创建训练容器（或模拟）"""
        container_id = f"sim_{session_id[:8]}"
        port = 22000 + hash(session_id) % 1000

        self._containers[container_id] = {
            "id": container_id,
            "session_id": session_id,
            "port": port,
            "status": "running",
            "cpu_usage": 0.0,
            "memory_usage": 0,
            "process_count": 128,
            "network_connections": 23,
        }

        if self.enabled:
            # 真实 Docker 创建逻辑
            import docker
            client = docker.from_env()
            container = client.containers.run(
                image=settings.DOCKER_BASE_IMAGE,
                name=f"training_{session_id[:8]}",
                detach=True,
                tty=True,
                stdin_open=True,
                ports={"22/tcp": port},
                cpu_count=int(settings.SANDBOX_CPU_LIMIT),
                mem_limit=settings.SANDBOX_MEMORY_LIMIT,
                remove=True,
            )
            self._containers[container_id] = {
                "id": container.id,
                "session_id": session_id,
                "port": port,
                "status": "running",
            }
            return container.id, port

        print(f"  [沙箱模拟] 创建容器 {container_id} (端口 {port})")
        return container_id, port

    def execute_command(self, container_id: str, command: str) -> dict:
        """在容器中执行命令（或模拟）"""
        if self.enabled and container_id in self._containers:
            try:
                import docker
                client = docker.from_env()
                container = client.containers.get(container_id)
                exit_code, output = container.exec_run(
                    cmd=["/bin/bash", "-c", command],
                    demux=False,
                )
                return {
                    "exit_code": exit_code,
                    "output": output.decode("utf-8", errors="replace") if output else "",
                }
            except Exception as e:
                return {"exit_code": -1, "output": f"Error: {str(e)}"}

        # 模拟命令执行 - 匹配常见命令给出模拟输出
        return self._simulate_command(command)

    def get_container_status(self, container_id: str) -> dict:
        """获取容器状态"""
        if self.enabled:
            try:
                import docker
                client = docker.from_env()
                container = client.containers.get(container_id)
                stats = container.stats(stream=False)
                return {
                    "running": container.status == "running",
                    "cpu_usage": stats["cpu_stats"]["cpu_usage"]["total_usage"],
                    "memory_usage": stats["memory_stats"]["usage"],
                    "memory_limit": stats["memory_stats"]["limit"],
                }
            except Exception:
                return {"running": False}

        # 模拟状态
        container = self._containers.get(container_id, {})
        return {
            "running": container.get("status") == "running",
            "cpu_usage": container.get("cpu_usage", 45.2),
            "memory_usage": container.get("memory_usage", 512),
            "memory_limit": 2048,
            "process_count": container.get("process_count", 128),
            "network_connections": container.get("network_connections", 23),
        }

    def destroy_container(self, container_id: str):
        """销毁容器"""
        if self.enabled:
            try:
                import docker
                client = docker.from_env()
                container = client.containers.get(container_id)
                container.stop(timeout=10)
            except Exception:
                pass

        self._containers.pop(container_id, None)
        print(f"  [沙箱模拟] 销毁容器 {container_id}")

    def _simulate_command(self, command: str) -> dict:
        """模拟命令执行输出"""
        cmd = command.strip().lower()

        # SUID 排查
        if "find" in cmd and "4000" in cmd:
            return {"exit_code": 0, "output": "/usr/bin/chfn\n/usr/bin/chsh\n/usr/bin/gpasswd\n/usr/bin/mount\n/usr/bin/su\n/usr/local/bin/.hidden_cp\n/usr/bin/base64\n/usr/bin/find"}
        if "find" in cmd and "2000" in cmd:
            return {"exit_code": 0, "output": "/usr/bin/crontab\n/usr/bin/wall\n/sbin/unix_chkpwd"}

        # 进程排查
        if cmd in ("ps -aux", "ps aux", "ps -ef"):
            return {
                "exit_code": 0,
                "output": (
                    "USER       PID %CPU %MEM    VSZ   RSS TTY      STAT START   TIME COMMAND\n"
                    "root         1  0.0  0.1  16964  1340 ?        Ss   00:00   0:00 init\n"
                    "root       100  0.2  0.5  45236  5120 ?        S    00:01   0:05 sshd\n"
                    "root       200 85.0  2.0 128456 20480 ?        R    00:05   5:30 bash /tmp/.miner.sh\n"
                    "root       201  0.0  0.1  12345  1024 ?        S    00:01   0:00 [kworker/0:0]\n"
                    "root       202  0.0  0.0      0     0 ?        S    00:01   0:00 nc -l -p 8080\n"
                    "root       203  0.0  0.0      0     0 ?        S    00:01   0:00 nc -l -p 4444\n"
                    "root       204  0.0  0.0      0     0 ?        S    00:01   0:00 nc -l -p 1337"
                ),
            }

        if cmd == "top":
            return {"exit_code": 0, "output": "top - 模拟输出 (CPU: 45.2%, 内存: 512MB/2GB)"}

        # 登录日志
        if cmd == "last":
            return {
                "exit_code": 0,
                "output": (
                    "root     pts/0        185.220.101.1    Mon Jan  1 01:00   still logged in\n"
                    "root     pts/0        91.121.87.1      Mon Jan  1 00:30 - 00:45  (00:15)\n"
                    "root     pts/0        5.188.62.1       Mon Jan  1 00:15 - 00:20  (00:05)"
                ),
            }
        if cmd == "lastb":
            return {
                "exit_code": 0,
                "output": (
                    "root     ssh:notty    10.0.1.1         Mon Jan  1 00:00 - 00:00  (00:00)\n"
                    "root     ssh:notty    10.0.2.2         Mon Jan  1 00:01 - 00:00  (00:00)\n"
                    "... 50 failed attempts ..."
                ),
            }

        # 网络连接
        if cmd in ("ss -tlnp", "ss -tulnp"):
            return {
                "exit_code": 0,
                "output": (
                    "State    Recv-Q   Send-Q     Local Address:Port     Peer Address:Port   Process\n"
                    "LISTEN   0        128              0.0.0.0:22            0.0.0.0:*       users:((\"sshd\",pid=100))\n"
                    "LISTEN   0        10               0.0.0.0:4444          0.0.0.0:*       users:((\"nc\",pid=202))\n"
                    "LISTEN   0        10               0.0.0.0:1337          0.0.0.0:*       users:((\"nc\",pid=204))\n"
                    "LISTEN   0        10               0.0.0.0:8080          0.0.0.0:*       users:((\"nc\",pid=203))"
                ),
            }
        if "lsof" in cmd and "i" in cmd:
            return {"exit_code": 0, "output": "nc       202  root    4u  IPv4  12345      0t0  TCP *:4444 (LISTEN)\nnc       203  root    4u  IPv4  12346      0t0  TCP *:8080 (LISTEN)\nnc       204  root    4u  IPv4  12347      0t0  TCP *:1337 (LISTEN)"}

        # 审计日志
        if "journalctl" in cmd and "sshd" in cmd:
            return {"exit_code": 0, "output": "Jan 01 00:00:01 server sshd[123]: Failed password for root from 10.0.1.1 port 22\nJan 01 00:01:15 server sshd[124]: Accepted password for root from 185.220.101.1 port 22"}

        if "auditctl" in cmd:
            return {"exit_code": 0, "output": "No rules defined. Use 'auditctl -h' for help."}

        # 用户/密码文件
        if cmd in ("cat /etc/passwd", "cat /etc/passwd 2>/dev/null"):
            return {"exit_code": 0, "output": "root:x:0:0:root:/root:/bin/bash\ndaemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin\n...\nhacker:x:1002:1002::/home/hacker:/bin/bash\nbackdoor:x:1005:1005::/home/backdoor:/bin/bash\nsysbackup:x:1006:1006::/home/sysbackup:/bin/nologin"}

        # 文件完整性
        if "rpm -Va" in cmd:
            return {"exit_code": 0, "output": "S.5....T.  /usr/bin/passwd\n.M....G..  /etc/passwd\n..5.....  /bin/su"}

        # 防火墙
        if "iptables" in cmd and "list" in cmd:
            return {"exit_code": 0, "output": "Chain INPUT (policy ACCEPT)\ntarget     prot opt source     destination\nChain FORWARD (policy ACCEPT)\ntarget     prot opt source     destination\nChain OUTPUT (policy ACCEPT)\ntarget     prot opt source     destination"}

        # SELinux
        if "sestatus" in cmd:
            return {"exit_code": 0, "output": "SELinux status:                 disabled\nCurrent mode:                   disabled\nMode from config file:           disabled"}

        if "getenforce" in cmd:
            return {"exit_code": 0, "output": "Disabled"}

        # 计划任务
        if "cat /etc/crontab" in cmd:
            return {"exit_code": 0, "output": "SHELL=/bin/bash\nPATH=/sbin:/bin:/usr/sbin:/usr/bin\n*/15 * * * * root /tmp/.malware.sh"}

        # 默认输出
        return {"exit_code": 0, "output": f"$ {command}\n(模拟输出: 命令已接收)"}


docker_manager = DockerManager()