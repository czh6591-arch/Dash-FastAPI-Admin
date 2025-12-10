-- ----------------------------
-- 会话表
-- ----------------------------
DROP TABLE IF EXISTS conversations;
CREATE TABLE conversations (
    conversation_id SERIAL PRIMARY KEY COMMENT '会话ID',
    user_id INTEGER NOT NULL COMMENT '用户ID',
    title VARCHAR(255) NOT NULL COMMENT '会话标题',
    status CHAR(1) NOT NULL DEFAULT '0' COMMENT '会话状态（0正常 1关闭）',
    del_flag CHAR(1) NOT NULL DEFAULT '0' COMMENT '删除标志（0代表存在 2代表删除）',
    create_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '更新时间',
    remark VARCHAR(500) NULL COMMENT '备注',
    CONSTRAINT fk_conversation_user FOREIGN KEY (user_id) REFERENCES sys_user(user_id) ON DELETE CASCADE
);

CREATE INDEX idx_conversation_user_id ON conversations(user_id);
CREATE INDEX idx_conversation_create_time ON conversations(create_time);

-- ----------------------------
-- 消息表
-- ----------------------------
DROP TABLE IF EXISTS messages;
CREATE TABLE messages (
    message_id SERIAL PRIMARY KEY COMMENT '消息ID',
    conversation_id INTEGER NOT NULL COMMENT '会话ID',
    role VARCHAR(20) NOT NULL COMMENT '角色（user/assistant/system）',
    seq INTEGER NOT NULL COMMENT '消息顺序',
    del_flag CHAR(1) NOT NULL DEFAULT '0' COMMENT '删除标志（0代表存在 2代表删除）',
    create_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    CONSTRAINT fk_message_conversation FOREIGN KEY (conversation_id) REFERENCES conversations(conversation_id) ON DELETE CASCADE
);

CREATE INDEX idx_message_conversation_id ON messages(conversation_id);
CREATE INDEX idx_message_seq ON messages(seq);

-- ----------------------------
-- 消息内容表
-- ----------------------------
DROP TABLE IF EXISTS message_contents;
CREATE TABLE message_contents (
    content_id SERIAL PRIMARY KEY COMMENT '内容ID',
    message_id INTEGER NOT NULL COMMENT '消息ID',
    content_type VARCHAR(20) NOT NULL COMMENT '内容类型（text/image/file）',
    text TEXT NULL COMMENT '文本内容',
    image_url VARCHAR(500) NULL COMMENT '图片地址',
    seq INTEGER NOT NULL COMMENT '内容顺序',
    create_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    CONSTRAINT fk_content_message FOREIGN KEY (message_id) REFERENCES messages(message_id) ON DELETE CASCADE
);

CREATE INDEX idx_content_message_id ON message_contents(message_id);
CREATE INDEX idx_content_seq ON message_contents(seq);

-- 自动更新update_time触发器
CREATE OR REPLACE FUNCTION update_modified_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.update_time = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_conversation_modtime BEFORE UPDATE ON conversations FOR EACH ROW EXECUTE FUNCTION update_modified_column();
