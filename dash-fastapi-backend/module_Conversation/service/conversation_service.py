from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from typing import List, Tuple, Optional
from module_Conversation.dao.conversation_dao import ConversationDao, MessageDao
from module_Conversation.entity.do.conversation_do import Conversation, Message
from module_Conversation.entity.vo.conversation_vo import (
    ConversationPageQueryModel, AddConversationModel, EditConversationModel,
    DeleteConversationModel, MessagePageQueryModel, AddMessageModel,
    EditMessageModel, DeleteMessageModel
)
from utils.response_util import ResponseUtil
from utils.log_util import logger


class ConversationService:
    """
    会话业务处理层
    """

    @classmethod
    async def get_conversation_list_services(
        cls, db: AsyncSession, query_param: ConversationPageQueryModel, user_id: int, is_page: bool = False
    ) -> Tuple[List[Conversation], int]:
        """
        获取会话列表
        """
        try:
            conversation_list, total = await ConversationDao.get_conversation_list(db, query_param, is_page, user_id)
            return conversation_list, total
        except Exception as e:
            logger.error(f"获取会话列表失败: {str(e)}")
            raise e

    @classmethod
    async def get_conversation_by_id_services(cls, db: AsyncSession, conversation_id: int, user_id: int) -> Optional[Conversation]:
        """
        根据ID获取会话详情
        """
        try:
            conversation = await ConversationDao.get_conversation_by_id(db, conversation_id, user_id)
            if not conversation:
                raise Exception(f"会话ID {conversation_id} 不存在或无权限访问")
            return conversation
        except Exception as e:
            logger.error(f"获取会话详情失败: {str(e)}")
            raise e

    @classmethod
    async def add_conversation_services(
        cls, db: AsyncSession, conversation: AddConversationModel, user_id: int, create_by: str
    ) -> ResponseUtil:
        """
        添加会话
        """
        try:
            await ConversationDao.add_conversation(db, conversation, user_id, create_by)
            await db.commit()
            return ResponseUtil.success(msg="添加会话成功")
        except SQLAlchemyError as e:
            await db.rollback()
            logger.error(f"添加会话失败: {str(e)}")
            raise Exception(f"添加会话失败: {str(e)}")
        except Exception as e:
            await db.rollback()
            logger.error(f"添加会话失败: {str(e)}")
            raise e

    @classmethod
    async def edit_conversation_services(
        cls, db: AsyncSession, conversation: EditConversationModel, user_id: int, update_by: str
    ) -> ResponseUtil:
        """
        编辑会话
        """
        try:
            # 检查会话是否存在且有权限
            exist_conversation = await ConversationDao.get_conversation_by_id(db, conversation.conversation_id, user_id)
            if not exist_conversation:
                raise Exception(f"会话ID {conversation.conversation_id} 不存在或无权限访问")

            rowcount = await ConversationDao.edit_conversation(db, conversation, update_by)
            if rowcount == 0:
                raise Exception(f"编辑会话失败，会话ID {conversation.conversation_id} 不存在")
            await db.commit()
            return ResponseUtil.success(msg="编辑会话成功")
        except SQLAlchemyError as e:
            await db.rollback()
            logger.error(f"编辑会话失败: {str(e)}")
            raise Exception(f"编辑会话失败: {str(e)}")
        except Exception as e:
            await db.rollback()
            logger.error(f"编辑会话失败: {str(e)}")
            raise e

    @classmethod
    async def delete_conversation_services(
        cls, db: AsyncSession, conversation: DeleteConversationModel, user_id: int
    ) -> ResponseUtil:
        """
        删除会话
        """
        try:
            rowcount = await ConversationDao.delete_conversation(db, conversation.conversation_id, user_id)
            if rowcount == 0:
                raise Exception("删除会话失败，会话ID不存在或无权限访问")
            await db.commit()
            return ResponseUtil.success(msg="删除会话成功")
        except SQLAlchemyError as e:
            await db.rollback()
            logger.error(f"删除会话失败: {str(e)}")
            raise Exception(f"删除会话失败: {str(e)}")
        except Exception as e:
            await db.rollback()
            logger.error(f"删除会话失败: {str(e)}")
            raise e


class MessageService:
    """
    消息业务处理层
    """

    @classmethod
    async def get_message_list_services(
        cls, db: AsyncSession, query_param: MessagePageQueryModel, user_id: int, is_page: bool = False
    ) -> Tuple[List[Message], int]:
        """
        获取消息列表
        """
        try:
            message_list, total = await MessageDao.get_message_list(db, query_param, is_page, user_id)
            return message_list, total
        except Exception as e:
            logger.error(f"获取消息列表失败: {str(e)}")
            raise e

    @classmethod
    async def get_message_by_id_services(cls, db: AsyncSession, message_id: int, user_id: int) -> Optional[Message]:
        """
        根据ID获取消息详情
        """
        try:
            message = await MessageDao.get_message_by_id(db, message_id, user_id)
            if not message:
                raise Exception(f"消息ID {message_id} 不存在或无权限访问")
            return message
        except Exception as e:
            logger.error(f"获取消息详情失败: {str(e)}")
            raise e

    @classmethod
    async def add_message_services(
        cls, db: AsyncSession, message: AddMessageModel, user_id: int
    ) -> ResponseUtil:
        """
        添加消息
        """
        try:
            # 检查会话是否存在且有权限
            exist_conversation = await ConversationDao.get_conversation_by_id(db, message.conversation_id, user_id)
            if not exist_conversation:
                raise Exception(f"会话ID {message.conversation_id} 不存在或无权限访问")

            await MessageDao.add_message(db, message)
            await db.commit()
            return ResponseUtil.success(msg="添加消息成功")
        except SQLAlchemyError as e:
            await db.rollback()
            logger.error(f"添加消息失败: {str(e)}")
            raise Exception(f"添加消息失败: {str(e)}")
        except Exception as e:
            await db.rollback()
            logger.error(f"添加消息失败: {str(e)}")
            raise e

    @classmethod
    async def edit_message_services(
        cls, db: AsyncSession, message: EditMessageModel, user_id: int
    ) -> ResponseUtil:
        """
        编辑消息
        """
        try:
            # 检查消息是否存在且有权限
            exist_message = await MessageDao.get_message_by_id(db, message.message_id, user_id)
            if not exist_message:
                raise Exception(f"消息ID {message.message_id} 不存在或无权限访问")

            rowcount = await MessageDao.edit_message(db, message)
            if rowcount == 0:
                raise Exception(f"编辑消息失败，消息ID {message.message_id} 不存在")
            await db.commit()
            return ResponseUtil.success(msg="编辑消息成功")
        except SQLAlchemyError as e:
            await db.rollback()
            logger.error(f"编辑消息失败: {str(e)}")
            raise Exception(f"编辑消息失败: {str(e)}")
        except Exception as e:
            await db.rollback()
            logger.error(f"编辑消息失败: {str(e)}")
            raise e

    @classmethod
    async def delete_message_services(
        cls, db: AsyncSession, message: DeleteMessageModel, user_id: int
    ) -> ResponseUtil:
        """
        删除消息
        """
        try:
            rowcount = await MessageDao.delete_message(db, message.message_id, user_id)
            if rowcount == 0:
                raise Exception("删除消息失败，消息ID不存在或无权限访问")
            await db.commit()
            return ResponseUtil.success(msg="删除消息成功")
        except SQLAlchemyError as e:
            await db.rollback()
            logger.error(f"删除消息失败: {str(e)}")
            raise Exception(f"删除消息失败: {str(e)}")
        except Exception as e:
            await db.rollback()
            logger.error(f"删除消息失败: {str(e)}")
            raise e