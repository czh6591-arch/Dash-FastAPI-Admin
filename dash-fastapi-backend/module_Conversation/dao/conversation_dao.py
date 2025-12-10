from sqlalchemy import and_, delete, desc, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload
from module_Conversation.entity.do.conversation_do import Conversation, Message, MessageContent
from module_Conversation.entity.vo.conversation_vo import (
    ConversationModel,
    ConversationQueryModel,
    MessageModel,
    MessageQueryModel,
)
from utils.page_util import PageUtil


class ConversationDao:
    """
    会话管理模块数据库操作层
    """

    @classmethod
    async def get_conversation_list(cls, db: AsyncSession, query_object: ConversationQueryModel, is_page: bool = False):
        """
        根据查询参数获取会话列表

        :param db: orm对象
        :param query_object: 查询参数
        :param is_page: 是否分页
        :return: 会话列表或分页会话列表
        """
        query = select(
            Conversation,
            func.count(Message.message_id).label('message_count')
        )\
        .outerjoin(Message, and_(
            Conversation.conversation_id == Message.conversation_id,
            Message.del_flag == '0'
        ))\
        .where(
            Conversation.del_flag == '0',
            Conversation.user_id == query_object.user_id if query_object.user_id else True,
            Conversation.conversation_id == query_object.conversation_id if query_object.conversation_id else True,
            Conversation.title.like(f'%{query_object.title}%') if query_object.title else True,
            Conversation.status == query_object.status if query_object.status else True
        )\
        .group_by(Conversation.conversation_id)\
        .order_by(desc(Conversation.update_time))

        if is_page:
            conversation_page = await PageUtil.paginate(db, query, query_object.page_num, query_object.page_size)
            return conversation_page
        else:
            conversation_list = (await db.execute(query)).all()
            return conversation_list

    @classmethod
    async def get_conversation_by_id(cls, db: AsyncSession, conversation_id: int, user_id: int):
        """
        根据会话ID和用户ID获取会话详情

        :param db: orm对象
        :param conversation_id: 会话ID
        :param user_id: 用户ID
        :return: 会话详情对象
        """
        conversation_info = (
            await db.execute(
                select(Conversation)
                .where(
                    Conversation.del_flag == '0',
                    Conversation.conversation_id == conversation_id,
                    Conversation.user_id == user_id
                )
            )
        ).scalars().first()

        return conversation_info

    @classmethod
    async def add_conversation(cls, db: AsyncSession, conversation: ConversationModel):
        """
        添加会话

        :param db: orm对象
        :param conversation: 会话对象
        :return: 添加结果
        """
        db_conversation = Conversation(**conversation.dict())
        db.add(db_conversation)
        await db.flush()

        return db_conversation

    @classmethod
    async def edit_conversation(cls, db: AsyncSession, conversation_id: int, conversation: ConversationModel):
        """
        编辑会话

        :param db: orm对象
        :param conversation_id: 会话ID
        :param conversation: 会话对象
        :return: 编辑结果
        """
        query = (
            update(Conversation)
            .where(Conversation.conversation_id == conversation_id)
            .values(**conversation.dict(exclude_unset=True))
        )
        await db.execute(query)

    @classmethod
    async def delete_conversation(cls, db: AsyncSession, conversation_ids: list[int], user_id: int):
        """
        删除会话

        :param db: orm对象
        :param conversation_ids: 会话ID列表
        :param user_id: 用户ID
        :return: 删除结果
        """
        query = (
            update(Conversation)
            .where(
                Conversation.conversation_id.in_(conversation_ids),
                Conversation.user_id == user_id
            )
            .values(del_flag='2')
        )
        await db.execute(query)


class MessageDao:
    """
    消息管理模块数据库操作层
    """

    @classmethod
    async def get_message_list(cls, db: AsyncSession, query_object: MessageQueryModel, user_id: int, is_page: bool = False):
        """
        根据查询参数获取消息列表

        :param db: orm对象
        :param query_object: 查询参数
        :param user_id: 用户ID
        :param is_page: 是否分页
        :return: 消息列表或分页消息列表
        """
        query = select(Message)\
        .options(joinedload(Message.content))\
        .join(Conversation, and_(
            Message.conversation_id == Conversation.conversation_id,
            Conversation.user_id == user_id,
            Conversation.del_flag == '0'
        ))\
        .where(
            Message.del_flag == '0',
            Message.conversation_id == query_object.conversation_id if query_object.conversation_id else True,
            Message.message_id == query_object.message_id if query_object.message_id else True,
            Message.role == query_object.role if query_object.role else True
        )\
        .order_by(Message.seq, Message.create_time)

        if is_page:
            message_page = await PageUtil.paginate(db, query, query_object.page_num, query_object.page_size)
            return message_page
        else:
            message_list = (await db.execute(query)).scalars().all()
            return message_list

    @classmethod
    async def get_message_by_id(cls, db: AsyncSession, message_id: int, user_id: int):
        """
        根据消息ID和用户ID获取消息详情

        :param db: orm对象
        :param message_id: 消息ID
        :param user_id: 用户ID
        :return: 消息详情对象
        """
        message_info = (
            await db.execute(
                select(Message)
                .options(joinedload(Message.content))
                .join(Conversation, and_(
                    Message.conversation_id == Conversation.conversation_id,
                    Conversation.user_id == user_id,
                    Conversation.del_flag == '0'
                ))
                .where(
                    Message.del_flag == '0',
                    Message.message_id == message_id
                )
            )
        ).scalars().first()

        return message_info

    @classmethod
    async def add_message(cls, db: AsyncSession, message: MessageModel):
        """
        添加消息

        :param db: orm对象
        :param message: 消息对象
        :return: 添加结果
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
                content_type=content.content_type,
                text=content.text,
                image_url=content.image_url,
                seq=content.seq
            )
            db.add(db_content)

        return db_message

    @classmethod
    async def edit_message(cls, db: AsyncSession, message_id: int, message: MessageModel):
        """
        编辑消息

        :param db: orm对象
        :param message_id: 消息ID
        :param message: 消息对象
        :return: 编辑结果
        """
        # 更新消息主表
        query = (
            update(Message)
            .where(Message.message_id == message_id)
            .values(
                role=message.role,
                seq=message.seq
            )
        )
        await db.execute(query)

        # 删除原有内容
        await db.execute(
            delete(MessageContent)
            .where(MessageContent.message_id == message_id)
        )

        # 添加新内容
        for content in message.contents:
            db_content = MessageContent(
                message_id=message_id,
                content_type=content.content_type,
                text=content.text,
                image_url=content.image_url,
                seq=content.seq
            )
            db.add(db_content)

    @classmethod
    async def delete_message(cls, db: AsyncSession, message_ids: list[int], user_id: int):
        """
        删除消息

        :param db: orm对象
        :param message_ids: 消息ID列表
        :param user_id: 用户ID
        :return: 删除结果
        """
        query = (
            update(Message)
            .where(
                Message.message_id.in_(message_ids),
                Message.conversation_id.in_(
                    select(Conversation.conversation_id)
                    .where(Conversation.user_id == user_id)
                )
            )
            .values(del_flag='2')
        )
        await db.execute(query)
