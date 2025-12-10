# 会话管理系统模块

## 一、模块简介

会话管理系统模块是基于FastAPI + SQLAlchemy异步框架开发的会话和消息管理系统，提供完整的CRUD操作，支持按用户ID和会话ID查询会话列表，实现用户权限隔离。

## 二、功能特性

### 1. 会话管理
- ✅ 按用户ID查询该用户的所有会话列表
- ✅ 按用户ID和会话ID查询单个会话详情
- ✅ 分页筛选功能支持
- ✅ 会话的增删改查操作
- ✅ 用户权限校验，仅能操作自己的会话

### 2. 消息管理
- ✅ 按会话ID查询消息列表
- ✅ 消息的增删改查操作
- ✅ 支持多种消息类型（文本、图片等）
- ✅ 用户权限校验，仅能操作自己会话中的消息

### 3. 技术特性
- ✅ Python 3.8+ 异步编程
- ✅ 参数化查询，防止SQL注入
- ✅ 完善的错误处理和异常抛出
- ✅ 索引优化，提升查询性能
- ✅ 级联删除，数据一致性保障
- ✅ JWT权限认证

## 三、目录结构

```
module_Conversation/
├── __init__.py              # 模块导出文件
├── annotation/
│   └── pydantic_annotation.py  # Pydantic验证配置
├── controller/
│   └── conversation_controller.py  # API路由控制器
├── dao/
│   └── conversation_dao.py  # 数据访问层
├── entity/
│   ├── do/
│   │   └── conversation_do.py  # 数据库实体类
│   └── vo/
│       └── conversation_vo.py  # 视图对象
├── service/
│   └── conversation_service.py  # 业务逻辑层
├── API文档.md               # 接口文档
├── README.md                # 模块说明文档
├── test_conversation.py     # 测试用例
└── 数据库操作说明.md         # 数据库操作说明
```

## 四、快速开始

### 1. 数据库初始化
执行SQL建表语句创建数据库表：
```bash
mysql -u root -p < sql/conversation.sql
```

### 2. 注册模块路由
在主应用中注册模块路由：
```python
from module_Conversation import conversation_router

app = FastAPI()
app.include_router(conversation_router, prefix="/api", tags=["会话管理"])
```

### 3. 启动服务
```bash
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

## 五、核心接口

### 会话接口
- `GET /conversation/list`: 获取会话列表
- `GET /conversation/detail/{conversation_id}`: 获取会话详情
- `POST /conversation`: 添加会话
- `PUT /conversation`: 编辑会话
- `DELETE /conversation`: 删除会话

### 消息接口
- `GET /conversation/message/list`: 获取消息列表
- `GET /conversation/message/detail/{message_id}`: 获取消息详情
- `POST /conversation/message`: 添加消息
- `PUT /conversation/message`: 编辑消息
- `DELETE /conversation/message`: 删除消息

详细接口文档请参考：[API文档.md](./API文档.md)

## 六、权限配置

模块需要以下权限标识：

| 权限标识                          | 说明                     |
|---------------------------------|------------------------|
| conversation:list               | 会话列表查看权限               |
| conversation:query              | 会话详情查看权限               |
| conversation:add                | 会话添加权限                 |
| conversation:edit               | 会话编辑权限                 |
| conversation:remove             | 会话删除权限                 |
| conversation:message:list       | 消息列表查看权限               |
| conversation:message:query      | 消息详情查看权限               |
| conversation:message:add        | 消息添加权限                 |
| conversation:message:edit       | 消息编辑权限                 |
| conversation:message:remove     | 消息删除权限                 |

## 七、数据库表结构

### 1. conversations（会话表）
| 字段名            | 类型         | 说明                     |
|-----------------|------------|------------------------|
| conversation_id | bigint     | 主键ID，自增               |
| user_id         | bigint     | 用户ID，外键关联users表       |
| title           | varchar(64)| 会话标题                   |
| status          | char(1)    | 会话状态（0正常 1结束）         |
| remark          | varchar(500)| 会话备注                  |
| create_by       | varchar(64)| 创建人                    |
| create_time     | datetime   | 创建时间                   |
| update_by       | varchar(64)| 更新人                    |
| update_time     | datetime   | 更新时间                   |

### 2. messages（消息表）
| 字段名            | 类型         | 说明                     |
|-----------------|------------|------------------------|
| message_id      | bigint     | 主键ID，自增               |
| conversation_id | bigint     | 会话ID，外键关联conversations表 |
| role            | varchar(32)| 角色（user/assistant/system） |
| seq             | int        | 消息序号                   |
| create_time     | datetime   | 创建时间                   |

### 3. message_contents（消息内容表）
| 字段名         | 类型         | 说明                     |
|--------------|------------|------------------------|
| content_id   | bigint     | 主键ID，自增               |
| message_id   | bigint     | 消息ID，外键关联messages表   |
| content_type | varchar(32)| 内容类型（text/image）       |
| text         | text       | 文本内容                   |
| image_url    | varchar(255)| 图片URL                  |
| seq          | int        | 内容序号                   |

详细建表语句请参考：[sql/conversation.sql](../sql/conversation.sql)

## 八、测试

### 运行测试用例
```bash
pytest module_Conversation/test_conversation.py -v
```

### 测试覆盖
- ✅ 会话CRUD操作测试
- ✅ 消息CRUD操作测试
- ✅ 权限验证测试
- ✅ 参数验证测试
- ✅ 异常处理测试

## 九、性能优化

### 1. 索引优化
- 所有查询都使用索引字段
- 复合索引优化常用的联合查询
- 避免全表扫描

### 2. 查询优化
- 使用预加载避免N+1查询
- 批量操作提升性能
- 分页查询优化

### 3. 连接池优化
- 合理配置连接池参数
- 连接自动回收机制

## 十、常见问题

### 1. 权限校验失败
请检查请求头是否携带正确的JWT Token，以及当前用户是否拥有对应的权限标识。

### 2. 会话查询为空
请确认查询条件中的user_id是否正确，以及当前用户是否拥有该会话的访问权限。

### 3. 级联删除失败
请检查外键关联配置是否正确，以及数据库用户是否拥有级联删除的权限。

## 十一、开发者指南

### 代码规范
- 遵循PEP 8代码规范
- 使用类型注解
- 使用异步编程模式
- 添加详细的注释

### 开发流程
1.  先定义数据库实体类
2.  定义Pydantic验证模型
3.  实现DAO层数据访问
4.  实现Service层业务逻辑
5.  实现Controller层API接口
6.  编写测试用例
7.  更新文档

## 十二、版本历史

### v1.0.0
- 基础CRUD功能实现
- 权限校验
- 分页查询
- 文档完善