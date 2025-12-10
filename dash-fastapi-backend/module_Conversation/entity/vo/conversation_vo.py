from datetime import datetime
from pydantic import BaseModel, ConfigDict
from typing import List, Optional


class ConversationQueryModel(BaseModel):
    """
    会话查询模型
    """
    user_id: Optional[int] = None
    conversation_id: Optional[int] = None
    title: Optional[str] = None
    status: Optional[str] = None
    page_num: Optional[int] = 1
    page_size: Optional[int] = 10


class ConversationModel(BaseModel):
    """
    会话基础模型
    """
    model_config = ConfigDict(from_attributes=True)
    
    conversation_id: Optional[int] = None
    user_id: Optional[int] = None
    title: str
    status: Optional[str] = '0'
    remark: Optional[str] = None


class ConversationDetailModel(ConversationModel):
    """
    会话详情模型
    """
    create_time: Optional[datetime] = None
    update_time: Optional[datetime] = None
    message_count: Optional[int] = 0


class MessageQueryModel(BaseModel):
    """
    消息查询模型
    """
    conversation_id: Optional[int] = None
    message_id: Optional[int] = None
    role: Optional[str] = None
    page_num: Optional[int] = 1
    page_size: Optional[int] = 20


class MessageContentModel(BaseModel):
    """
    消息内容模型
    """
    model_config = ConfigDict(from_attributes=True)
    
    content_id: Optional[int] = None
    content_type: str
    text: Optional[str] = None
    image_url: Optional[str] = None
    seq: int = 0


class MessageModel(BaseModel):
    """
    消息基础模型
    """
    model_config = ConfigDict(from_attributes=True)
    
    message_id: Optional[int] = None
    conversation_id: int
    role: str
    seq: int = 0
    contents: List[MessageContentModel] = []


class MessageDetailModel(MessageModel):
    """
    消息详情模型
    """
    create_time: Optional[datetime] = None


class ConversationDeleteModel(BaseModel):
    """
    会话删除模型
    """
    conversation_ids: List[int]


class MessageDeleteModel(BaseModel):
    """
    消息删除模型
    """
    message_ids: List[int]


class ConversationPageResponse(BaseModel):
    """
    会话分页响应模型
    """
    code: int = 200
    msg: str = '查询成功'
    total: int = 0
    rows: List[ConversationDetailModel] = []


class MessagePageResponse(BaseModel):
    """
    消息分页响应模型
    """
    code: int = 200
    msg: str = '查询成功'
    total: int = 0
    rows: List[MessageDetailModel] = []
