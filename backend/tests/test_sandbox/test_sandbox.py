"""沙箱模块测试"""


def test_sandbox_service():
    from app.services.sandbox_service import SandboxService

    service = SandboxService()
    # 仅测试接口存在性，不实际创建容器
    assert hasattr(service, "create_sandbox")
    assert hasattr(service, "execute_in_sandbox")
    assert hasattr(service, "destroy_sandbox")