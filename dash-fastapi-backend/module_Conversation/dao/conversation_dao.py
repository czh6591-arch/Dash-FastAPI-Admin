from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, func, desc
from typing import List, Optional, Tuple
from module_Conversation.entity.do.conversation_do import Conversation, Message, MessageContent
from module_Conversation.entity.vo.conversation_vo import ConversationPageQueryModel, AddConversationModel, EditConversationModel, AddMessageModel, EditMessageModel, MessagePageQueryModel


class ConversationDao:
    """
    会话数据访问层
    """

    @classmethod
    async def get_conversation_list(
        cls, db: AsyncSession, query_param: ConversationPageQueryModel, is_page: bool = False, user_id: int = None
    ) -> Tuple[List[Conversation], int]:
        """
        获取会话列表
        """
        query = select(Conversation)

        # 用户只能查询自己的会话
        if user_id:
            query = query.where(Conversation.user_id == user_id)

        # 按会话ID查询单个会话
        if query_param.conversation_id:
            query = query.where(Conversation.conversation_id == query_param.conversation_id)

        # 其他查询条件
        if query_param.title:
            query = query.where(Conversation.title.like(f'%{query_param.title}%'))
        if query_param.status:
            query = query.where(Conversation.status == query_param.status)
        if query_param.del_flag is not None:
            query = query.where(Conversation.del_flag == query_param.del_flag)
        else:
            query = query.where(Conversation.del_flag == '0')

        # 按创建时间倒序
        query = query.order_by(desc(Conversation.create_time))

        total = 0
        if is_page:
            # 分页查询
            total = await db.scalar(select(func.count(1)).from_statement(query))
            query = query.offset((query_param.page_num - 1) * query_param.page_size).limit(query_param.page_size)

        conversation_list = (await db.scalars(query)).all()

        return conversation_list, total

    @classmethod
    async def get_conversation_by_id(cls, db: AsyncSession, conversation_id: int, user_id: int = None) -> Optional[Conversation]:
        """
        根据ID获取会话
        """
        query = select(Conversation).where(Conversation.conversation_id == conversation_id, Conversation.del_flag == '0')
        if user_id:
            query = query.where(Conversation.user_id == user_id)
        conversation = await db.scalar(query)

        return conversation

    @classmethod
    async def add_conversation(cls, db: AsyncSession, conversation: AddConversationModel, user_id: int, create_by: str) -> Conversation:
        """
        添加会话
        """
        db_conversation = Conversation(
            user_id=user_id,
            title=conversation.title,
            status=conversation.status,
            remark=conversation.remark,
            create_by=create_by
        )
        db.add(db_conversation)
        await db.flush()

        return db_conversation

    @classmethod
    async def edit_conversation(cls, db: AsyncSession, conversation: EditConversationModel, update_by: str) -> int:
        """
        编辑会话
        """
        update_data = {
            Conversation.title: conversation.title,
            Conversation.status: conversation.status,
            Conversation.remark: conversation.remark,
            Conversation.update_by: update_by,
            Conversation.update_time: func.now()
        }
        result = await db.execute(
            update(Conversation)
            .where(Conversation.conversation_id == conversation.conversation_id, Conversation.del_flag == '0')
            .values(update_data)
        )

        return result.rowcount

    @classmethod
    async def delete_conversation(cls, db: AsyncSession, conversation_id_list: List[int], user_id: int = None) -> int:
        """
        删除会话（逻辑删除）
        """
        query = delete(Conversation).where(Conversation.conversation_id.in_(conversation_id_list))
        if user_id:
            query = query.where(Conversation.user_id == user_id)
        result = await db.execute(query)

        return result.rowcount


class MessageDao:
    """
    消息数据访问层
    """

    @classmethod
    async def get_message_list(
        cls, db: AsyncSession, query_param: MessagePageQueryModel, is_page: bool = False, user_id: int = None
    ) -> Tuple[List[Message], int]:
        """
        获取消息列表
        """
        query = select(Message).join(Conversation)

        # 用户只能查询自己会话的消息
        if user_id:
            query = query.where(Conversation.user_id == user_id)

        # 按会话ID查询
        query = query.where(Message.conversation_id == query_param.conversation_id)

        # 其他查询条件
        if query_param.role:
            query = query.where(Message.role == query_param.role)
        if Message.del_flag is not None:
            query = query.where(Message.del_flag == '0')
        else:
            query = query.where(Message.del_flag == '0')

        # 按消息顺序排序
        query = query.order_by(Message.seq)

        total = 0
        if is_page:
            # 分页查询
            total_stmt = select(func.count(1)).from_statement(query)
            total = await db.scalar(total_stmt)
            query = query.offset((query_param.page_num - 1) * query_param.page_size).limit(query_param.page_size)

        message_list = (await db.scalars(query)).all()

        return message_list, total

    @classmethod
    async def get_message_by_id(cls, db: AsyncSession, message_id: int, user_id: int = None) -> Optional[Message]:
        """
        根据ID获取消息
        """
        query = select(Message).join(Conversation).where(Message.message_id == message_id, Message.del_flag == '0')
        if user_id:
            query = query.where(Conversation.user_id == user_id)
        message = await db.scalar(query)

        return message

    @classmethod
    async def add_message(cls, db: AsyncSession, message: AddMessageModel) -> Message:
        """
        添加消息
        """
        db_message = Message(
            conversation_id=message.conversation_id,
            role=message.role,
            seq=message.seq
        )
        db.add(db_message)
        await db.flush()

        # 添加消息内容
        for content in message.contents:
            db_content = MessageContent(
                message_id=db_message.message_id,
                content_type=content['content_type'],
                text=content.get('text', ''),
                image_url=content.get('image_url', ''),
                seq=content['seq']
            )
            db.add(db_content)

        return db_message

    @classmethod
    async def edit_message(cls, db: AsyncSession, message: EditMessageModel) -> int:
        """
        编辑消息
        """
        update_data = {}
        if message.role:
            update_data[Message.role] = message.role
        if message.seq:
            update_data[Message.seq] = message.seq

        result = await db.execute(
            update(Message)
            .where(Message.message_id == message.message_id, Message.del_flag == '0')
            .values(update_data)
        )

        # 更新消息内容
        if message.contents:
            # 删除原有内容
            await db.execute(
                delete(MessageContent).where(MessageContent.message_id == message.message_id)
            )
            # 添加新内容
            for content in message.contents:
                db_content = MessageContent(
                    message_id=message.message_id,
                    content_type=content['content_type'],
                    text=content.get('text', ''),
                    image_url=content.get('image_url', ''),
                    seq=content['seq']
                )
                db.add(db_content)

        return result.rowcount

    @classmethod
    async def delete_message(cls, db: AsyncSession, message_id_list: List[int], user_id: int = None) -> int:
        """
        删除消息（逻辑删除）
        """
        query = delete(Message).where(Message.message_id.in_(message_id_list))
        if user_id:
            query = query.join(Conversation).where(Conversation.user_id == user_id)
        result = await db.execute(query)

        return result.rowcount