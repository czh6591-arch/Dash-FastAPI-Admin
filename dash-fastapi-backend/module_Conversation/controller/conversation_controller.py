from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic_validation_decorator import ValidateFields
from config.get_db import get_db
from module_admin.annotation.log_annotation import Log
from module_admin.aspect.interface_auth import CheckUserInterfaceAuth
from module_admin.service.login_service import LoginService
from module_admin.entity.vo.user_vo import CurrentUserModel
from module_Conversation.entity.vo.conversation_vo import (
    AddConversationModel, EditConversationModel, DeleteConversationModel,
    ConversationPageQueryModel, MessagePageQueryModel, AddMessageModel,
    EditMessageModel, DeleteMessageModel
)
from module_Conversation.service.conversation_service import ConversationService, MessageService
from config.enums import BusinessType
from utils.log_util import logger
from utils.page_util import PageResponseModel
from utils.response_util import ResponseUtil


conversationController = APIRouter(prefix='/conversation', dependencies=[Depends(LoginService.get_current_user)])


@conversationController.get(
    '/list', response_model=PageResponseModel, dependencies=[Depends(CheckUserInterfaceAuth('conversation:list'))]
)
async def get_conversation_list(
    request: Request,
    conversation_page_query: ConversationPageQueryModel = Query(),
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user)
):
    """
    获取会话列表
    支持两种查询场景：
    1. 按用户ID查询该用户的所有会话列表
    2. 按用户ID和会话ID查询单个会话的详情
    """
    try:
        conversation_list, total = await ConversationService.get_conversation_list_services(
            query_db, conversation_page_query, current_user.user.user_id, is_page=True
        )
        logger.info('获取会话列表成功')
        return ResponseUtil.success(model_content=PageResponseModel(
            rows=conversation_list,
            total=total,
            page_num=conversation_page_query.page_num,
            page_size=conversation_page_query.page_size
        ))
    except Exception as e:
        logger.error(f'获取会话列表失败: {str(e)}')
        return ResponseUtil.error(msg=str(e))


@conversationController.get(
    '/detail/{conversation_id}', dependencies=[Depends(CheckUserInterfaceAuth('conversation:query'))]
)
async def get_conversation_detail(
    request: Request,
    conversation_id: int,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user)
):
    """
    获取会话详情
    """
    try:
        conversation = await ConversationService.get_conversation_by_id_services(
            query_db, conversation_id, current_user.user.user_id
        )
        logger.info(f'获取会话ID {conversation_id} 详情成功')
        return ResponseUtil.success(data=conversation)
    except Exception as e:
        logger.error(f'获取会话详情失败: {str(e)}')
        return ResponseUtil.error(msg=str(e))


@conversationController.post('', dependencies=[Depends(CheckUserInterfaceAuth('conversation:add'))])
@ValidateFields(validate_model='add_conversation')
@Log(title='会话管理', business_type=BusinessType.INSERT)
async def add_conversation(
    request: Request,
    add_conversation: AddConversationModel,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user)
):
    """
    添加会话
    """
    try:
        add_result = await ConversationService.add_conversation_services(
            query_db, add_conversation, current_user.user.user_id, current_user.user.user_name
        )
        logger.info(f'用户 {current_user.user.user_name} 添加会话成功')
        return add_result
    except Exception as e:
        logger.error(f'添加会话失败: {str(e)}')
        return ResponseUtil.error(msg=str(e))


@conversationController.put('', dependencies=[Depends(CheckUserInterfaceAuth('conversation:edit'))])
@ValidateFields(validate_model='edit_conversation')
@Log(title='会话管理', business_type=BusinessType.UPDATE)
async def edit_conversation(
    request: Request,
    edit_conversation: EditConversationModel,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user)
):
    """
    编辑会话
    """
    try:
        edit_result = await ConversationService.edit_conversation_services(
            query_db, edit_conversation, current_user.user.user_id, current_user.user.user_name
        )
        logger.info(f'用户 {current_user.user.user_name} 编辑会话ID {edit_conversation.conversation_id} 成功')
        return edit_result
    except Exception as e:
        logger.error(f'编辑会话失败: {str(e)}')
        return ResponseUtil.error(msg=str(e))


@conversationController.delete('', dependencies=[Depends(CheckUserInterfaceAuth('conversation:remove'))])
@Log(title='会话管理', business_type=BusinessType.DELETE)
async def delete_conversation(
    request: Request,
    delete_conversation: DeleteConversationModel,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user)
):
    """
    删除会话
    """
    try:
        delete_result = await ConversationService.delete_conversation_services(
            query_db, delete_conversation, current_user.user.user_id
        )
        logger.info(f'用户 {current_user.user.user_name} 删除会话成功')
        return delete_result
    except Exception as e:
        logger.error(f'删除会话失败: {str(e)}')
        return ResponseUtil.error(msg=str(e))


# ------------------------------ 消息接口 ------------------------------


@conversationController.get(
    '/message/list', response_model=PageResponseModel, dependencies=[Depends(CheckUserInterfaceAuth('conversation:message:list'))]
)
async def get_message_list(
    request: Request,
    message_page_query: MessagePageQueryModel = Query(),
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user)
):
    """
    获取消息列表
    """
    try:
        message_list, total = await MessageService.get_message_list_services(
            query_db, message_page_query, current_user.user.user_id, is_page=True
        )
        logger.info('获取消息列表成功')
        return ResponseUtil.success(model_content=PageResponseModel(
            rows=message_list,
            total=total,
            page_num=message_page_query.page_num,
            page_size=message_page_query.page_size
        ))
    except Exception as e:
        logger.error(f'获取消息列表失败: {str(e)}')
        return ResponseUtil.error(msg=str(e))


@conversationController.get(
    '/message/detail/{message_id}', dependencies=[Depends(CheckUserInterfaceAuth('conversation:message:query'))]
)
async def get_message_detail(
    request: Request,
    message_id: int,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user)
):
    """
    获取消息详情
    """
    try:
        message = await MessageService.get_message_by_id_services(
            query_db, message_id, current_user.user.user_id
        )
        logger.info(f'获取消息ID {message_id} 详情成功')
        return ResponseUtil.success(data=message)
    except Exception as e:
        logger.error(f'获取消息详情失败: {str(e)}')
        return ResponseUtil.error(msg=str(e))


@conversationController.post('/message', dependencies=[Depends(CheckUserInterfaceAuth('conversation:message:add'))])
@ValidateFields(validate_model='add_message')
@Log(title='消息管理', business_type=BusinessType.INSERT)
async def add_message(
    request: Request,
    add_message: AddMessageModel,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user)
):
    """
    添加消息
    """
    try:
        add_result = await MessageService.add_message_services(
            query_db, add_message, current_user.user.user_id
        )
        logger.info(f'用户 {current_user.user.user_name} 添加消息成功')
        return add_result
    except Exception as e:
        logger.error(f'添加消息失败: {str(e)}')
        return ResponseUtil.error(msg=str(e))


@conversationController.put('/message', dependencies=[Depends(CheckUserInterfaceAuth('conversation:message:edit'))])
@ValidateFields(validate_model='edit_message')
@Log(title='消息管理', business_type=BusinessType.UPDATE)
async def edit_message(
    request: Request,
    edit_message: EditMessageModel,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user)
):
    """
    编辑消息
    """
    try:
        edit_result = await MessageService.edit_message_services(
            query_db, edit_message, current_user.user.user_id
        )
        logger.info(f'用户 {current_user.user.user_name} 编辑消息ID {edit_message.message_id} 成功')
        return edit_result
    except Exception as e:
        logger.error(f'编辑消息失败: {str(e)}')
        return ResponseUtil.error(msg=str(e))


@conversationController.delete('/message', dependencies=[Depends(CheckUserInterfaceAuth('conversation:message:remove'))])
@Log(title='消息管理', business_type=BusinessType.DELETE)
async def delete_message(
    request: Request,
    delete_message: DeleteMessageModel,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user)
):
    """
    删除消息
    """
    try:
        delete_result = await MessageService.delete_message_services(
            query_db, delete_message, current_user.user.user_id
        )
        logger.info(f'用户 {current_user.user.user_name} 删除消息成功')
        return delete_result
    except Exception as e:
        logger.error(f'删除消息失败: {str(e)}')
        return ResponseUtil.error(msg=str(e))