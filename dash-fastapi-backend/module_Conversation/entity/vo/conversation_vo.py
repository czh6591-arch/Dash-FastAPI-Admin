from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional, List


class ConversationModel(BaseModel):
    """
    会话基础模型
    """
    conversation_id: Optional[int] = Field(None, description='会话ID')
    user_id: Optional[int] = Field(None, description='用户ID')
    title: Optional[str] = Field(None, description='会话标题')
    status: Optional[str] = Field(None, description='会话状态')
    del_flag: Optional[str] = Field(None, description='删除标志')
    create_by: Optional[str] = Field(None, description='创建者')
    create_time: Optional[datetime] = Field(None, description='创建时间')
    update_by: Optional[str] = Field(None, description='更新者')
    update_time: Optional[datetime] = Field(None, description='更新时间')
    remark: Optional[str] = Field(None, description='备注')

    class Config:
        orm_mode = True


class ConversationPageQueryModel(BaseModel):
    """
    会话分页查询模型
    """
    page_num: int = Field(1, description='页码')
    page_size: int = Field(10, description='每页条数')
    user_id: Optional[int] = Field(None, description='用户ID')
    conversation_id: Optional[int] = Field(None, description='会话ID')
    title: Optional[str] = Field(None, description='会话标题')
    status: Optional[str] = Field(None, description='会话状态')

    class Config:
        orm_mode = True


class AddConversationModel(BaseModel):
    """
    添加会话模型
    """
    title: str = Field(..., description='会话标题')
    status: Optional[str] = Field('0', description='会话状态')
    remark: Optional[str] = Field(None, description='备注')

    class Config:
        orm_mode = True


class EditConversationModel(BaseModel):
    """
    编辑会话模型
    """
    conversation_id: int = Field(..., description='会话ID')
    title: str = Field(..., description='会话标题')
    status: str = Field(..., description='会话状态')
    remark: Optional[str] = Field(None, description='备注')

    class Config:
        orm_mode = True


class DeleteConversationModel(BaseModel):
    """
    删除会话模型
    """
    conversation_id: List[int] = Field(..., description='会话ID列表')

    class Config:
        orm_mode = True


class MessageModel(BaseModel):
    """
    消息基础模型
    """
    message_id: Optional[int] = Field(None, description='消息ID')
    conversation_id: Optional[int] = Field(None, description='会话ID')
    role: Optional[str] = Field(None, description='角色')
    seq: Optional[int] = Field(None, description='消息顺序')
    del_flag: Optional[str] = Field(None, description='删除标志')
    create_time: Optional[datetime] = Field(None, description='创建时间')

    class Config:
        orm_mode = True


class MessagePageQueryModel(BaseModel):
    """
    消息分页查询模型
    """
    page_num: int = Field(1, description='页码')
    page_size: int = Field(10, description='每页条数')
    conversation_id: int = Field(..., description='会话ID')
    role: Optional[str] = Field(None, description='角色')

    class Config:
        orm_mode = True


class AddMessageModel(BaseModel):
    """
    添加消息模型
    """
    conversation_id: int = Field(..., description='会话ID')
    role: str = Field(..., description='角色')
    seq: int = Field(..., description='消息顺序')
    contents: List[dict] = Field(..., description='消息内容列表')

    class Config:
        orm_mode = True


class EditMessageModel(BaseModel):
    """
    编辑消息模型
    """
    message_id: int = Field(..., description='消息ID')
    role: Optional[str] = Field(None, description='角色')
    seq: Optional[int] = Field(None, description='消息顺序')
    contents: Optional[List[dict]] = Field(None, description='消息内容列表')

    class Config:
        orm_mode = True


class DeleteMessageModel(BaseModel):
    """
    删除消息模型
    """
    message_id: List[int] = Field(..., description='消息ID列表')

    class Config:
        orm_mode = True


class MessageContentModel(BaseModel):
    """
    消息内容模型
    """
    content_id: Optional[int] = Field(None, description='内容ID')
    message_id: Optional[int] = Field(None, description='消息ID')
    content_type: str = Field(..., description='内容类型')
    text: Optional[str] = Field(None, description='文本内容')
    image_url: Optional[str] = Field(None, description='图片地址')
    seq: int = Field(..., description='内容顺序')
    create_time: Optional[datetime] = Field(None, description='创建时间')

    class Config:
        orm_mode = True


class CurrentUserModel(BaseModel):
    """
    当前用户模型
    """
    user: ConversationModel

    class Config:
        orm_mode = True