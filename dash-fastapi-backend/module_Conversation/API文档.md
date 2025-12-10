# 会话管理系统模块接口文档

## 一、接口概述

会话管理系统模块提供会话和消息的完整CRUD操作，支持按用户ID和会话ID查询会话列表，实现了用户权限隔离，用户仅能操作自己的会话和消息。

## 二、接口列表

### 1. 会话管理接口

#### 1.1 获取会话列表
```
GET /conversation/list
```
**功能说明**：支持两种查询场景
1.  按用户ID查询该用户的所有会话列表
2.  按用户ID和会话ID查询单个会话的详情

**请求参数**:
| 参数名           | 类型   | 必填 | 说明                     |
|----------------|------|----|------------------------|
| page_num       | int  | 否  | 页码，默认1                |
| page_size      | int  | 否  | 每页条数，默认10             |
| user_id        | int  | 否  | 用户ID（自动从当前登录用户获取）    |
| conversation_id| int  | 否  | 会话ID，传入则查询单个会话详情       |
| title          | str  | 否  | 会话标题，支持模糊查询            |
| status         | str  | 否  | 会话状态（0正常 1结束）          |

**响应示例**:
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "rows": [
      {
        "conversation_id": 1,
        "user_id": 1,
        "title": "测试会话",
        "status": "0",
        "create_time": "2024-01-01 12:00:00",
        "update_time": "2024-01-01 12:00:00"
      }
    ],
    "total": 1,
    "page_num": 1,
    "page_size": 10
  }
}
```

#### 1.2 获取会话详情
```
GET /conversation/detail/{conversation_id}
```

**功能说明**：根据会话ID获取会话详情

**路径参数**:
| 参数名           | 类型   | 必填 | 说明                     |
|----------------|------|----|------------------------|
| conversation_id| int  | 是  | 会话ID                   |

#### 1.3 添加会话
```
POST /conversation
```

**请求体**:
```json
{
  "title": "新会话标题",
  "status": "0",
  "remark": "会话备注"
}
```

#### 1.4 编辑会话
```
PUT /conversation
```

**请求体**:
```json
{
  "conversation_id": 1,
  "title": "修改后的会话标题",
  "status": "1",
  "remark": "修改后的会话备注"
}
```

#### 1.5 删除会话
```
DELETE /conversation
```

**请求体**:
```json
{
  "conversation_id": [1, 2, 3]
}
```

---

### 2. 消息管理接口

#### 2.1 获取消息列表
```
GET /conversation/message/list
```

**请求参数**:
| 参数名           | 类型   | 必填 | 说明                     |
|----------------|------|----|------------------------|
| page_num       | int  | 否  | 页码，默认1                |
| page_size      | int  | 否  | 每页条数，默认10             |
| conversation_id| int  | 是  | 会话ID                   |
| role           | str  | 否  | 角色（user/assistant/system） |

#### 2.2 获取消息详情
```
GET /conversation/message/detail/{message_id}
```

#### 2.3 添加消息
```
POST /conversation/message
```

**请求体**:
```json
{
  "conversation_id": 1,
  "role": "user",
  "seq": 1,
  "contents": [
    {
      "content_type": "text",
      "text": "你好",
      "seq": 1
    }
  ]
}
```

#### 2.4 编辑消息
```
PUT /conversation/message
```

**请求体**:
```json
{
  "message_id": 1,
  "role": "user",
  "seq": 1,
  "contents": [
    {
      "content_type": "text",
      "text": "修改后的消息内容",
      "seq": 1
    }
  ]
}
```

#### 2.5 删除消息
```
DELETE /conversation/message
```

**请求体**:
```json
{
  "message_id": [1, 2, 3]
}
```

## 三、权限说明

所有接口都需要携带JWT Token进行认证，用户仅能访问和操作自己创建的会话和消息。

需要配置以下权限标识：
- `conversation:list`: 会话列表查看权限
- `conversation:query`: 会话详情查看权限
- `conversation:add`: 会话添加权限
- `conversation:edit`: 会话编辑权限
- `conversation:remove`: 会话删除权限
- `conversation:message:list`: 消息列表查看权限
- `conversation:message:query`: 消息详情查看权限
- `conversation:message:add`: 消息添加权限
- `conversation:message:edit`: 消息编辑权限
- `conversation:message:remove`: 消息删除权限