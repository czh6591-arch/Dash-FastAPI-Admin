import pytest
import asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from module_Conversation.entity.do.conversation_do import Conversation, Message, MessageContent
from module_Conversation.entity.vo.conversation_vo import AddConversationModel, AddMessageModel


@pytest.mark.asyncio
async def test_add_conversation(client: AsyncClient, db: AsyncSession, current_user):
    """
    测试添加会话
    """
    # 准备测试数据
    add_conversation = AddConversationModel(
        title="测试会话标题",
        status="0",
        remark="测试会话备注"
    )

    # 发送请求
    response = await client.post(
        "/conversation",
        json=add_conversation.dict(),
        headers={"Authorization": f"Bearer {current_user.token}"}
    )

    # 断言
    assert response.status_code == 200
    assert response.json()["code"] == 200
    assert response.json()["msg"] == "添加会话成功"


@pytest.mark.asyncio
async def test_get_conversation_list(client: AsyncClient, db: AsyncSession, current_user):
    """
    测试获取会话列表
    """
    # 先添加测试数据
    conversation = Conversation(
        user_id=current_user.user.user_id,
        title="测试会话标题",
        status="0",
        create_by=current_user.user.user_name
    )
    db.add(conversation)
    await db.commit()

    # 发送请求
    response = await client.get(
        "/conversation/list",
        params={"page_num": 1, "page_size": 10},
        headers={"Authorization": f"Bearer {current_user.token}"}
    )

    # 断言
    assert response.status_code == 200
    assert response.json()["code"] == 200
    assert response.json()["data"]["total"] >= 1


@pytest.mark.asyncio
async def test_get_conversation_detail(client: AsyncClient, db: AsyncSession, current_user):
    """
    测试获取会话详情
    """
    # 先添加测试数据
    conversation = Conversation(
        user_id=current_user.user.user_id,
        title="测试会话标题",
        status="0",
        create_by=current_user.user.user_name
    )
    db.add(conversation)
    await db.commit()

    # 发送请求
    response = await client.get(
        f"/conversation/detail/{conversation.conversation_id}",
        headers={"Authorization": f"Bearer {current_user.token}"}
    )

    # 断言
    assert response.status_code == 200
    assert response.json()["code"] == 200
    assert response.json()["data"]["conversation_id"] == conversation.conversation_id


@pytest.mark.asyncio
async def test_edit_conversation(client: AsyncClient, db: AsyncSession, current_user):
    """
    测试编辑会话
    """
    # 先添加测试数据
    conversation = Conversation(
        user_id=current_user.user.user_id,
        title="测试会话标题",
        status="0",
        create_by=current_user.user.user_name
    )
    db.add(conversation)
    await db.commit()

    # 发送请求
    response = await client.put(
        "/conversation",
        json={
            "conversation_id": conversation.conversation_id,
            "title": "修改后的会话标题",
            "status": "1",
            "remark": "修改后的会话备注"
        },
        headers={"Authorization": f"Bearer {current_user.token}"}
    )

    # 断言
    assert response.status_code == 200
    assert response.json()["code"] == 200
    assert response.json()["msg"] == "编辑会话成功"


@pytest.mark.asyncio
async def test_delete_conversation(client: AsyncClient, db: AsyncSession, current_user):
    """
    测试删除会话
    """
    # 先添加测试数据
    conversation = Conversation(
        user_id=current_user.user.user_id,
        title="测试会话标题",
        status="0",
        create_by=current_user.user.user_name
    )
    db.add(conversation)
    await db.commit()

    # 发送请求
    response = await client.delete(
        "/conversation",
        json={"conversation_id": [conversation.conversation_id]},
        headers={"Authorization": f"Bearer {current_user.token}"}
    )

    # 断言
    assert response.status_code == 200
    assert response.json()["code"] == 200
    assert response.json()["msg"] == "删除会话成功"


@pytest.mark.asyncio
async def test_add_message(client: AsyncClient, db: AsyncSession, current_user):
    """
    测试添加消息
    """
    # 先添加测试会话
    conversation = Conversation(
        user_id=current_user.user.user_id,
        title="测试会话标题",
        status="0",
        create_by=current_user.user.user_name
    )
    db.add(conversation)
    await db.commit()

    # 发送请求
    response = await client.post(
        "/conversation/message",
        json={
            "conversation_id": conversation.conversation_id,
            "role": "user",
            "seq": 1,
            "contents": [
                {
                    "content_type": "text",
                    "text": "测试消息内容",
                    "seq": 1
                }
            ]
        },
        headers={"Authorization": f"Bearer {current_user.token}"}
    )

    # 断言
    assert response.status_code == 200
    assert response.json()["code"] == 200
    assert response.json()["msg"] == "添加消息成功"


@pytest.mark.asyncio
async def test_get_message_list(client: AsyncClient, db: AsyncSession, current_user):
    """
    测试获取消息列表
    """
    # 先添加测试数据
    conversation = Conversation(
        user_id=current_user.user.user_id,
        title="测试会话标题",
        status="0",
        create_by=current_user.user.user_name
    )
    db.add(conversation)
    await db.commit()

    message = Message(
        conversation_id=conversation.conversation_id,
        role="user",
        seq=1
    )
    db.add(message)
    await db.commit()

    # 发送请求
    response = await client.get(
        "/conversation/message/list",
        params={"conversation_id": conversation.conversation_id, "page_num": 1, "page_size": 10},
        headers={"Authorization": f"Bearer {current_user.token}"}
    )

    # 断言
    assert response.status_code == 200
    assert response.json()["code"] == 200
    assert response.json()["data"]["total"] >= 1


@pytest.mark.asyncio
async def test_permission_validation(client: AsyncClient, db: AsyncSession, another_user):
    """
    测试权限验证：用户不能访问其他用户的会话
    """
    # 用户1添加会话
    conversation = Conversation(
        user_id=1,
        title="用户1的会话",
        status="0",
        create_by="user1"
    )
    db.add(conversation)
    await db.commit()

    # 使用用户2的token访问用户1的会话
    response = await client.get(
        f"/conversation/detail/{conversation.conversation_id}",
        headers={"Authorization": f"Bearer {another_user.token}"}
    )

    # 断言应该无权限访问
    assert response.status_code == 200
    assert response.json()["code"] != 200
    assert "无权限访问" in response.json()["msg"]