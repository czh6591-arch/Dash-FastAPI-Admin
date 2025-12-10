from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic_validation_decorator import ValidateFields
from config.get_db import get_db
from module_admin.annotation.log_annotation import Log
from module_admin.aspect.interface_auth import CheckUserInterfaceAuth
from module_admin.service.login_service import LoginService
from module_admin.entity.vo.user_vo import CurrentUserModel
from module_Conversation.entity.vo.conversation_vo import (
    ConversationDeleteModel,
    ConversationModel,
    ConversationQueryModel,
    ConversationPageResponse,
    MessageDeleteModel,
    MessageModel,
    MessageQueryModel,
    MessagePageResponse
)
from module_Conversation.service.conversation_service import ConversationService, MessageService
from config.enums import BusinessType
from utils.log_util import logger
from utils.response_util import ResponseUtil


conversationController = APIRouter(prefix='/conversation', dependencies=[Depends(LoginService.get_current_user)])


@conversationController.get(
    '/list', response_model=ConversationPageResponse, dependencies=[Depends(CheckUserInterfaceAuth('conversation:list'))]
)
async def get_conversation_list(
    request: Request,
    conversation_query: ConversationQueryModel = Query(),
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
):
    """
    获取会话列表接口
    支持场景1：按用户ID查询该用户的所有会话列表
    支持场景2：按用户ID和会话ID查询单个会话的详情
    支持分页筛选
    """
    conversation_page_query_result = await ConversationService.get_conversation_list_services(
        query_db, conversation_query, current_user
    )
    logger.info('获取会话列表成功')

    return ResponseUtil.success(model_content=conversation_page_query_result)


@conversationController.post('', dependencies=[Depends(CheckUserInterfaceAuth('conversation:add'))])
@ValidateFields(validate_model='conversation')
@Log(title='会话管理', business_type=BusinessType.INSERT)
async def add_conversation(
    request: Request,
    conversation: ConversationModel,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
):
    """
    添加会话接口
    """
    add_conversation_result = await ConversationService.add_conversation_services(query_db, conversation, current_user)
    logger.info('添加会话成功')

    return ResponseUtil.success(data=add_conversation_result, msg='添加成功')


@conversationController.put('', dependencies=[Depends(CheckUserInterfaceAuth('conversation:edit'))])
@ValidateFields(validate_model='conversation')
@Log(title='会话管理', business_type=BusinessType.UPDATE)
async def edit_conversation(
    request: Request,
    conversation_id: int = Query(...),
    conversation: ConversationModel = Query(),
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
):
    """
    编辑会话接口
    """
    edit_conversation_result = await ConversationService.edit_conversation_services(query_db, conversation_id, conversation, current_user)
    logger.info('编辑会话成功')

    return ResponseUtil.success(msg=edit_conversation_result['message'])


@conversationController.delete('', dependencies=[Depends(CheckUserInterfaceAuth('conversation:remove'))])
@Log(title='会话管理', business_type=BusinessType.DELETE)
async def delete_conversation(
    request: Request,
    delete_info: ConversationDeleteModel,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
):
    """
    删除会话接口
    """
    delete_conversation_result = await ConversationService.delete_conversation_services(query_db, delete_info, current_user)
    logger.info('删除会话成功')

    return ResponseUtil.success(msg=delete_conversation_result['message'])


# 消息管理接口

@conversationController.get(
    '/message/list', response_model=MessagePageResponse, dependencies=[Depends(CheckUserInterfaceAuth('conversation:message:list'))]
)
async def get_message_list(
    request: Request,
    message_query: MessageQueryModel = Query(),
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
):
    """
    获取消息列表接口
    """
    message_page_query_result = await MessageService.get_message_list_services(
        query_db, message_query, current_user
    )
    logger.info('获取消息列表成功')

    return ResponseUtil.success(model_content=message_page_query_result)


@conversationController.get(
    '/message/{message_id}', dependencies=[Depends(CheckUserInterfaceAuth('conversation:message:query'))]
)
async def get_message_detail(
    request: Request,
    message_id: int,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
):
    """
    获取消息详情接口
    """
    message_detail = await MessageService.get_message_by_id_services(query_db, message_id, current_user)
    logger.info('获取消息详情成功')

    return ResponseUtil.success(data=message_detail)


@conversationController.post('/message', dependencies=[Depends(CheckUserInterfaceAuth('conversation:message:add'))])
@ValidateFields(validate_model='message')
@Log(title='消息管理', business_type=BusinessType.INSERT)
async def add_message(
    request: Request,
    message: MessageModel,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
):
    """
    添加消息接口
    """
    add_message_result = await MessageService.add_message_services(query_db, message, current_user)
    logger.info('添加消息成功')

    return ResponseUtil.success(data=add_message_result, msg='添加成功')


@conversationController.put('/message', dependencies=[Depends(CheckUserInterfaceAuth('conversation:message:edit'))])
@ValidateFields(validate_model='message')
@Log(title='消息管理', business_type=BusinessType.UPDATE)
async def edit_message(
    request: Request,
    message_id: int = Query(...),
    message: MessageModel = Query(),
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
):
    """
    编辑消息接口
    """
    edit_message_result = await MessageService.edit_message_services(query_db, message_id, message, current_user)
    logger.info('编辑消息成功')

    return ResponseUtil.success(msg=edit_message_result['message'])


@conversationController.delete('/message', dependencies=[Depends(CheckUserInterfaceAuth('conversation:message:remove'))])
@Log(title='消息管理', business_type=BusinessType.DELETE)
async def delete_message(
    request: Request,
    delete_info: MessageDeleteModel,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
):
    """
    删除消息接口
    """
    delete_message_result = await MessageService.delete_message_services(query_db, delete_info, current_user)
    logger.info('删除消息成功')

    return ResponseUtil.success(msg=delete_message_result['message'])
