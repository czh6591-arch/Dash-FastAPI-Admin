# 会话管理系统接口文档

## 一、接口概述

会话管理系统提供完整的会话和消息CRUD功能，支持按用户ID和会话ID查询会话列表。所有接口都需要进行权限校验，用户仅能操作自己的会话和消息。

## 二、接口列表

### 1. 会话管理接口

#### 1.1 获取会话列表

**接口地址**: `/conversation/list`
**请求方式**: GET
**接口权限**: `conversation:list`
**请求参数**: 
```python
class ConversationQueryModel:
    conversation_id: Optional[int] = None  # 会话ID，可选，传入时查询单个会话详情
    user_id: Optional[int] = None           # 用户ID，可选，不传时默认使用当前登录用户ID
    title: Optional[str] = None             # 会话标题模糊查询
    status: Optional[str] = None            # 会话状态
    page: int = 1                           # 页码
    page_size: int = 10                     # 每页数量
```

**返回示例**:
```json
{
  "code": 200,
  "data": {
    "page": 1,
    "page_size": 10,
    "total": 100,
    "list": [
      {
        "conversation_id": 1,
        "user_id": 1001,
        "title": "测试会话",
        "status": "active",
        "create_time": "2025-06-10 12:00:00",
        "update_time": "2025-06-10 12:00:00"
      }
    ]
  },
  "message": "成功"
}
```

#### 1.2 添加会话

**接口地址**: `/conversation`
**请求方式**: POST
**接口权限**: `conversation:add`
**请求参数**:
```python
class ConversationModel:
    title: str          # 会话标题
    status: str = "active"  # 会话状态，默认active
```

**返回示例**:
```json
{
  "code": 200,
  "data": {
    "conversation_id": 1,
    "user_id": 1001,
    "title": "测试会话",
    "status": "active"
  },
  "message": "添加成功"
}
```

#### 1.3 编辑会话

**接口地址**: `/conversation`
**请求方式**: PUT
**接口权限**: `conversation:edit`
**请求参数**:
| 参数名 | 类型 | 说明 |
|--------|------|------|
| conversation_id | int | 会话ID（必填） |
| title | str | 会话标题 |
| status | str | 会话状态 |

#### 1.4 删除会话

**接口地址**: `/conversation`
**请求方式**: DELETE
**接口权限**: `conversation:remove`
**请求参数**:
```python
class ConversationDeleteModel:
    conversation_ids: List[int]  # 会话ID列表
```

### 2. 消息管理接口

#### 2.1 获取消息列表

**接口地址**: `/conversation/message/list`
**请求方式**: GET
**接口权限**: `conversation:message:list`
**请求参数**:
```python
class MessageQueryModel:
    message_id: Optional[int] = None       # 消息ID，可选
    conversation_id: int                   # 会话ID（必填）
    role: Optional[str] = None             # 角色(user/assistant)
    page: int = 1                          # 页码
    page_size: int = 20                    # 每页数量
```

#### 2.2 获取消息详情

**接口地址**: `/conversation/message/{message_id}`
**请求方式**: GET
**接口权限**: `conversation:message:query`

#### 2.3 添加消息

**接口地址**: `/conversation/message`
**请求方式**: POST
**接口权限**: `conversation:message:add`
**请求参数**:
```python
class MessageModel:
    conversation_id: int          # 会话ID
    role: str                     # 角色(user/assistant)
    seq: int                      # 消息序号
    contents: List[MessageContentModel] = []  # 消息内容列表

class MessageContentModel:
    content_type: str             # 内容类型(text/image/file)
    text: Optional[str] = None    # 文本内容
    image_url: Optional[str] = None  # 图片地址
    seq: int                      # 内容序号
```

#### 2.4 编辑消息

**接口地址**: `/conversation/message`
**请求方式**: PUT
**接口权限**: `conversation:message:edit`
**请求参数**:
| 参数名 | 类型 | 说明 |
|--------|------|------|
| message_id | int | 消息ID（必填） |
| role | str | 角色 |
| seq | int | 消息序号 |

#### 2.5 删除消息

**接口地址**: `/conversation/message`
**请求方式**: DELETE
**接口权限**: `conversation:message:remove`
**请求参数**:
```python
class MessageDeleteModel:
    message_ids: List[int]  # 消息ID列表
```

## 三、权限说明

所有接口都需要以下前置校验：
1. 用户必须已登录（通过JWT Token校验）
2. 用户必须拥有对应接口权限
3. 用户只能访问自己创建的会话和消息

## 四、错误码说明

| 错误码 | 说明 |
|--------|------|
| 401 | 未登录或Token已过期 |
| 403 | 无接口访问权限 |
| 404 | 会话或消息不存在 |
| 400 | 请求参数错误 |
| 500 | 服务器内部错误 |
