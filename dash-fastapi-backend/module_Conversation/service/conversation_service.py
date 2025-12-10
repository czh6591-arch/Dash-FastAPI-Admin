from sqlalchemy.ext.asyncio import AsyncSession
from module_Conversation.dao.conversation_dao import ConversationDao, MessageDao
from module_Conversation.entity.vo.conversation_vo import (
    ConversationDeleteModel,
    ConversationModel,
    ConversationQueryModel,
    ConversationDetailModel,
    MessageDeleteModel,
    MessageModel,
    MessageQueryModel,
    MessageDetailModel
)
from exceptions.exception import ServiceException, PermissionException
from utils.log_util import logger


class ConversationService:
    """
    会话管理模块业务逻辑层
    """

    @classmethod
    async def get_conversation_list_services(cls, db: AsyncSession, query_object: ConversationQueryModel, current_user):
        """
        获取会话列表业务处理

        :param db: orm对象
        :param query_object: 查询参数
        :param current_user: 当前用户信息
        :return: 会话列表
        """
        try:
            # 权限校验：用户只能查询自己的会话
            query_object.user_id = current_user.user_id
            
            if query_object.conversation_id:
                # 查询单个会话详情
                conversation = await ConversationDao.get_conversation_by_id(db, query_object.conversation_id, current_user.user_id)
                if not conversation:
                    raise ServiceException(code=404, msg='会话不存在或无权限访问')
                
                # 获取消息数量
                count_result = await ConversationDao.get_conversation_list(db, query_object, is_page=False)
                message_count = count_result[0].message_count if count_result else 0
                
                conversation_detail = ConversationDetailModel.from_orm(conversation)
                conversation_detail.message_count = message_count
                
                return {
                    'total': 1,
                    'rows': [conversation_detail]
                }
            else:
                # 查询会话列表
                conversation_page = await ConversationDao.get_conversation_list(db, query_object, is_page=True)
                
                # 转换为响应模型
                rows = []
                for item in conversation_page.get('rows', []):
                    conversation_obj, message_count = item
                    conversation_detail = ConversationDetailModel.from_orm(conversation_obj)
                    conversation_detail.message_count = message_count
                    rows.append(conversation_detail)
                
                return {
                    'total': conversation_page.get('total', 0),
                    'rows': rows
                }
        except ServiceException as e:
            logger.error(f'获取会话列表失败: {e.msg}')
            raise e
        except Exception as e:
            logger.error(f'获取会话列表异常: {str(e)}')
            raise ServiceException(code=500, msg=f'获取会话列表异常: {str(e)}')

    @classmethod
    async def add_conversation_services(cls, db: AsyncSession, conversation: ConversationModel, current_user):
        """
        添加会话业务处理

        :param db: orm对象
        :param conversation: 会话对象
        :param current_user: 当前用户信息
        :return: 添加结果
        """
        try:
            # 设置创建用户
            conversation.user_id = current_user.user_id
            
            # 添加会话
            db_conversation = await ConversationDao.add_conversation(db, conversation)
            await db.commit()
            
            return ConversationDetailModel.from_orm(db_conversation)
        except ServiceException as e:
            await db.rollback()
            logger.error(f'添加会话失败: {e.msg}')
            raise e
        except Exception as e:
            await db.rollback()
            logger.error(f'添加会话异常: {str(e)}')
            raise ServiceException(code=500, msg=f'添加会话异常: {str(e)}')

    @classmethod
    async def edit_conversation_services(cls, db: AsyncSession, conversation_id: int, conversation: ConversationModel, current_user):
        """
        编辑会话业务处理

        :param db: orm对象
        :param conversation_id: 会话ID
        :param conversation: 会话对象
        :param current_user: 当前用户信息
        :return: 编辑结果
        """
        try:
            # 校验会话是否存在且属于当前用户
            db_conversation = await ConversationDao.get_conversation_by_id(db, conversation_id, current_user.user_id)
            if not db_conversation:
                raise ServiceException(code=404, msg='会话不存在或无权限访问')
            
            # 编辑会话
            await ConversationDao.edit_conversation(db, conversation_id, conversation)
            await db.commit()
            
            return {'message': '编辑成功'}
        except ServiceException as e:
            await db.rollback()
            logger.error(f'编辑会话失败: {e.msg}')
            raise e
        except Exception as e:
            await db.rollback()
            logger.error(f'编辑会话异常: {str(e)}')
            raise ServiceException(code=500, msg=f'编辑会话异常: {str(e)}')

    @classmethod
    async def delete_conversation_services(cls, db: AsyncSession, delete_info: ConversationDeleteModel, current_user):
        """
        删除会话业务处理

        :param db: orm对象
        :param delete_info: 删除信息
        :param current_user: 当前用户信息
        :return: 删除结果
        """
        try:
            # 删除会话
            await ConversationDao.delete_conversation(db, delete_info.conversation_ids, current_user.user_id)
            await db.commit()
            
            return {'message': '删除成功'}
        except ServiceException as e:
            await db.rollback()
            logger.error(f'删除会话失败: {e.msg}')
            raise e
        except Exception as e:
            await db.rollback()
            logger.error(f'删除会话异常: {str(e)}')
            raise ServiceException(code=500, msg=f'删除会话异常: {str(e)}')


class MessageService:
    """
    消息管理模块业务逻辑层
    """

    @classmethod
    async def get_message_list_services(cls, db: AsyncSession, query_object: MessageQueryModel, current_user):
        """
        获取消息列表业务处理

        :param db: orm对象
        :param query_object: 查询参数
        :param current_user: 当前用户信息
        :return: 消息列表
        """
        try:
            if not query_object.conversation_id:
                raise ServiceException(code=400, msg='会话ID不能为空')
            
            # 查询消息列表
            message_page = await MessageDao.get_message_list(db, query_object, current_user.user_id, is_page=True)
            
            # 转换为响应模型
            rows = []
            for message in message_page.get('rows', []):
                message_detail = MessageDetailModel.from_orm(message)
                message_detail.contents = message.content
                rows.append(message_detail)
            
            return {
                'total': message_page.get('total', 0),
                'rows': rows
            }
        except ServiceException as e:
            logger.error(f'获取消息列表失败: {e.msg}')
            raise e
        except Exception as e:
            logger.error(f'获取消息列表异常: {str(e)}')
            raise ServiceException(code=500, msg=f'获取消息列表异常: {str(e)}')

    @classmethod
    async def get_message_by_id_services(cls, db: AsyncSession, message_id: int, current_user):
        """
        获取单个消息详情业务处理

        :param db: orm对象
        :param message_id: 消息ID
        :param current_user: 当前用户信息
        :return: 消息详情
        """
        try:
            # 查询消息详情
            message = await MessageDao.get_message_by_id(db, message_id, current_user.user_id)
            if not message:
                raise ServiceException(code=404, msg='消息不存在或无权限访问')
            
            message_detail = MessageDetailModel.from_orm(message)
            message_detail.contents = message.content
            
            return message_detail
        except ServiceException as e:
            logger.error(f'获取消息详情失败: {e.msg}')
            raise e
        except Exception as e:
            logger.error(f'获取消息详情异常: {str(e)}')
            raise ServiceException(code=500, msg=f'获取消息详情异常: {str(e)}')

    @classmethod
    async def add_message_services(cls, db: AsyncSession, message: MessageModel, current_user):
        """
        添加消息业务处理

        :param db: orm对象
        :param message: 消息对象
        :param current_user: 当前用户信息
        :return: 添加结果
        """
        try:
            # 校验会话是否存在且属于当前用户
            conversation = await ConversationDao.get_conversation_by_id(db, message.conversation_id, current_user.user_id)
            if not conversation:
                raise ServiceException(code=404, msg='会话不存在或无权限访问')
            
            # 添加消息
            db_message = await MessageDao.add_message(db, message)
            await db.commit()
            
            message_detail = MessageDetailModel.from_orm(db_message)
            message_detail.contents = message.contents
            
            return message_detail
        except ServiceException as e:
            await db.rollback()
            logger.error(f'添加消息失败: {e.msg}')
            raise e
        except Exception as e:
            await db.rollback()
            logger.error(f'添加消息异常: {str(e)}')
            raise ServiceException(code=500, msg=f'添加消息异常: {str(e)}')

    @classmethod
    async def edit_message_services(cls, db: AsyncSession, message_id: int, message: MessageModel, current_user):
        """
        编辑消息业务处理

        :param db: orm对象
        :param message_id: 消息ID
        :param message: 消息对象
        :param current_user: 当前用户信息
        :return: 编辑结果
        """
        try:
            # 校验消息是否存在且属于当前用户
            db_message = await MessageDao.get_message_by_id(db, message_id, current_user.user_id)
            if not db_message:
                raise ServiceException(code=404, msg='消息不存在或无权限访问')
            
            # 编辑消息
            await MessageDao.edit_message(db, message_id, message)
            await db.commit()
            
            return {'message': '编辑成功'}
        except ServiceException as e:
            await db.rollback()
            logger.error(f'编辑消息失败: {e.msg}')
            raise e
        except Exception as e:
            await db.rollback()
            logger.error(f'编辑消息异常: {str(e)}')
            raise ServiceException(code=500, msg=f'编辑消息异常: {str(e)}')

    @classmethod
    async def delete_message_services(cls, db: AsyncSession, delete_info: MessageDeleteModel, current_user):
        """
        删除消息业务处理

        :param db: orm对象
        :param delete_info: 删除信息
        :param current_user: 当前用户信息
        :return: 删除结果
        """
        try:
            # 删除消息
            await MessageDao.delete_message(db, delete_info.message_ids, current_user.user_id)
            await db.commit()
            
            return {'message': '删除成功'}
        except ServiceException as e:
            await db.rollback()
            logger.error(f'删除消息失败: {e.msg}')
            raise e
        except Exception as e:
            await db.rollback()
            logger.error(f'删除消息异常: {str(e)}')
            raise ServiceException(code=500, msg=f'删除消息异常: {str(e)}')
