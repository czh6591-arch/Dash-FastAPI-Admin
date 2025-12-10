import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from module_admin.entity.do.user_do import SysUser
from module_Conversation.entity.do.conversation_do import Conversation, Message, MessageContent


@pytest.mark.asyncio
async def test_get_conversation_list(async_client: AsyncClient, test_db: AsyncSession, current_user: SysUser):
    """
    测试获取会话列表接口
    1. 测试按用户ID查询所有会话
    2. 测试按用户ID和会话ID查询单个会话
    """
    # 先创建测试会话
    test_conversation = Conversation(
        user_id=current_user.user_id,
        title="测试会话1",
        status="active"
    )
    test_db.add(test_conversation)
    await test_db.commit()
    await test_db.refresh(test_conversation)

    # 测试查询所有会话
    response = await async_client.get(f"/conversation/list?user_id={current_user.user_id}")
    assert response.status_code == 200
    assert response.json()['code'] == 200
    assert len(response.json()['data']['list']) >= 1

    # 测试查询单个会话
    response = await async_client.get(f"/conversation/list?conversation_id={test_conversation.conversation_id}&user_id={current_user.user_id}")
    assert response.status_code == 200
    assert response.json()['code'] == 200
    assert response.json()['data']['list'][0]['conversation_id'] == test_conversation.conversation_id


@pytest.mark.asyncio
async def test_add_conversation(async_client: AsyncClient, current_user: SysUser):
    """
    测试添加会话接口
    """
    request_data = {
        "title": "新增测试会话",
        "status": "active"
    }
    
    response = await async_client.post("/conversation", json=request_data)
    assert response.status_code == 200
    assert response.json()['code'] == 200
    assert response.json()['data']['title'] == "新增测试会话"
    assert response.json()['data']['user_id'] == current_user.user_id


@pytest.mark.asyncio
async def test_edit_conversation(async_client: AsyncClient, test_db: AsyncSession, current_user: SysUser):
    """
    测试编辑会话接口
    """
    # 创建测试会话
    test_conversation = Conversation(
        user_id=current_user.user_id,
        title="原始标题",
        status="active"
    )
    test_db.add(test_conversation)
    await test_db.commit()
    await test_db.refresh(test_conversation)

    # 编辑会话
    response = await async_client.put(
        f"/conversation?conversation_id={test_conversation.conversation_id}&title=修改后的标题&status=inactive"
    )
    assert response.status_code == 200
    assert response.json()['code'] == 200
    assert response.json()['message'] == '修改成功'


@pytest.mark.asyncio
async def test_delete_conversation(async_client: AsyncClient, test_db: AsyncSession, current_user: SysUser):
    """
    测试删除会话接口
    """
    # 创建测试会话
    test_conversation = Conversation(
        user_id=current_user.user_id,
        title="测试会话",
        status="active"
    )
    test_db.add(test_conversation)
    await test_db.commit()
    await test_db.refresh(test_conversation)

    # 删除会话
    response = await async_client.delete(
        "/conversation",
        json={"conversation_ids": [test_conversation.conversation_id]}
    )
    assert response.status_code == 200
    assert response.json()['code'] == 200
    assert response.json()['message'] == '删除成功'


@pytest.mark.asyncio
async def test_get_message_list(async_client: AsyncClient, test_db: AsyncSession, current_user: SysUser):
    """
    测试获取消息列表接口
    """
    # 创建测试会话
    test_conversation = Conversation(
        user_id=current_user.user_id,
        title="测试会话",
        status="active"
    )
    test_db.add(test_conversation)
    await test_db.commit()
    await test_db.refresh(test_conversation)

    # 创建测试消息
    test_message = Message(
        conversation_id=test_conversation.conversation_id,
        role="user",
        seq=1
    )
    test_db.add(test_message)
    await test_db.commit()
    await test_db.refresh(test_message)

    # 查询消息列表
    response = await async_client.get(f"/conversation/message/list?conversation_id={test_conversation.conversation_id}")
    assert response.status_code == 200
    assert response.json()['code'] == 200
    assert len(response.json()['data']['list']) >= 1


@pytest.mark.asyncio
async def test_add_message(async_client: AsyncClient, test_db: AsyncSession, current_user: SysUser):
    """
    测试添加消息接口
    """
    # 创建测试会话
    test_conversation = Conversation(
        user_id=current_user.user_id,
        title="测试会话",
        status="active"
    )
    test_db.add(test_conversation)
    await test_db.commit()
    await test_db.refresh(test_conversation)

    # 添加消息
    request_data = {
        "conversation_id": test_conversation.conversation_id,
        "role": "user",
        "seq": 1,
        "contents": [
            {
                "content_type": "text",
                "text": "你好",
                "seq": 1
            }
        ]
    }

    response = await async_client.post("/conversation/message", json=request_data)
    assert response.status_code == 200
    assert response.json()['code'] == 200
    assert response.json()['data']['role'] == "user"


@pytest.mark.asyncio
async def test_permission_check(async_client: AsyncClient, test_db: AsyncSession, other_user: SysUser):
    """
    测试权限校验，用户不能访问不属于自己的会话
    """
    # 创建属于其他用户的会话
    test_conversation = Conversation(
        user_id=other_user.user_id,
        title="其他用户的会话",
        status="active"
    )
    test_db.add(test_conversation)
    await test_db.commit()
    await test_db.refresh(test_conversation)

    # 当前用户尝试访问其他用户的会话
    response = await async_client.get(f"/conversation/list?conversation_id={test_conversation.conversation_id}")
    assert response.status_code == 403
    assert response.json()['message'] == '无权限访问该会话'
