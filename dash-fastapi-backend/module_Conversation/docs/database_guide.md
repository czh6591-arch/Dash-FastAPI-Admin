# 会话管理系统数据库操作说明

## 一、数据库表结构

### 1. 会话表 (conversations)

| 字段名 | 类型 | 说明 |
|--------|------|------|
| conversation_id | int | 主键，自增 |
| user_id | int | 外键，关联users表user_id |
| title | varchar(255) | 会话标题 |
| status | varchar(50) | 会话状态（active/inactive） |
| create_time | datetime | 创建时间 |
| update_time | datetime | 更新时间 |

**索引**:
- PRIMARY KEY (conversation_id)
- INDEX idx_conversation_user_id (user_id)
- INDEX idx_conversation_status (status)

### 2. 消息表 (messages)

| 字段名 | 类型 | 说明 |
|--------|------|------|
| message_id | int | 主键，自增 |
| conversation_id | int | 外键，关联conversations表conversation_id |
| role | varchar(50) | 角色（user/assistant） |
| seq | int | 消息序号 |
| create_time | datetime | 创建时间 |
| update_time | datetime | 更新时间 |

**索引**:
- PRIMARY KEY (message_id)
- INDEX idx_message_conversation_id (conversation_id)
- INDEX idx_message_role (role)

### 3. 消息内容表 (message_contents)

| 字段名 | 类型 | 说明 |
|--------|------|------|
| content_id | int | 主键，自增 |
| message_id | int | 外键，关联messages表message_id |
| content_type | varchar(50) | 内容类型（text/image/file） |
| text | text | 文本内容 |
| image_url | varchar(500) | 图片地址 |
| seq | int | 内容序号 |
| create_time | datetime | 创建时间 |

**索引**:
- PRIMARY KEY (content_id)
- INDEX idx_content_message_id (message_id)
- INDEX idx_content_type (content_type)

## 二、外键关联与级联操作

### 1. 外键关系
- `conversations.user_id` → `users.user_id` (ON DELETE CASCADE)
- `messages.conversation_id` → `conversations.conversation_id` (ON DELETE CASCADE)
- `message_contents.message_id` → `messages.message_id` (ON DELETE CASCADE)

### 2. 级联删除说明
- 删除用户时，会自动删除该用户的所有会话
- 删除会话时，会自动删除该会话下的所有消息
- 删除消息时，会自动删除该消息下的所有内容

## 三、事务配置

### 1. 全局事务配置
项目使用SQLAlchemy的异步事务管理，所有数据库操作默认开启事务：
```python
async with async_session() as session:
    async with session.begin():
        # 数据库操作
```

### 2. 业务事务边界
- **会话创建**: 创建会话时自动开启事务
- **消息创建**: 创建消息及消息内容使用同一个事务
- **批量操作**: 批量删除会话/消息时使用事务保证原子性

### 3. 事务回滚策略
当发生以下情况时自动回滚事务：
- 数据库操作异常
- 权限校验失败
- 参数校验失败
- 业务逻辑校验失败

## 四、索引使用建议

### 1. 查询优化建议
1. **按用户ID查询会话**: 使用`idx_conversation_user_id`索引
2. **按会话ID查询消息**: 使用`idx_message_conversation_id`索引
3. **按角色筛选消息**: 使用`idx_message_role`索引
4. **分页查询**: 所有分页查询都通过主键或索引字段进行排序

### 2. 避免全表扫描
- 禁止使用`SELECT *`查询，只查询需要的字段
- 避免在WHERE条件中使用函数操作索引字段
- 对于大数据量的表，定期分析索引使用情况

## 五、参数化查询

所有数据库操作都使用参数化查询，防止SQL注入攻击：

```python
# 正确写法
result = await session.execute(
    select(Conversation)
    .where(Conversation.user_id == user_id)
    .where(Conversation.status == status)
)

# 错误写法（禁止使用）
result = await session.execute(
    f"SELECT * FROM conversations WHERE user_id = {user_id} AND status = '{status}'"
)
```

## 六、性能优化

### 1. 查询优化
- 使用批量查询替代循环单查
- 使用JOIN查询替代多次单表查询
- 合理使用缓存热点数据

### 2. 写入优化
- 批量插入减少IO操作
- 避免不必要的索引更新
- 使用异步写入提高并发性能

### 3. 分页优化
- 使用游标分页替代传统的limit offset分页
- 控制每页数据量（建议20-50条）

## 七、数据备份与恢复

### 1. 备份策略
- 每日全量备份数据库
- 每小时增量备份事务日志
- 备份文件异地存储

### 2. 恢复流程
1. 停止应用服务
2. 恢复最新全量备份
3. 恢复增量备份
4. 验证数据完整性
5. 启动应用服务

## 八、常见问题

### 1. 外键冲突
当出现外键冲突错误时，检查以下内容：
- 关联的父表记录是否存在
- 是否有其他表引用了当前记录
- 是否开启了外键校验

### 2. 死锁问题
避免死锁的方法：
- 按固定顺序获取锁
- 减少事务持有时间
- 避免在事务中执行耗时操作

### 3. 慢查询优化
1. 开启慢查询日志
2. 分析慢查询语句
3. 添加合适的索引
4. 重构复杂查询
