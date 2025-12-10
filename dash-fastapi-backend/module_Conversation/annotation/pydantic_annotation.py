from pydantic_validation_decorator import ValidationConfig


# 添加会话验证规则
ValidationConfig.add_validation_config(
    'add_conversation',
    {
        'title': {
            'minLength': 1,
            'maxLength': 255,
            'messages': {
                'minLength': '会话标题不能为空',
                'maxLength': '会话标题不能超过255个字符'
            }
        },
        'status': {
            'enum': ['0', '1'],
            'messages': {
                'enum': '会话状态只能是0或1'
            }
        }
    }
)

# 编辑会话验证规则
ValidationConfig.add_validation_config(
    'edit_conversation',
    {
        'conversation_id': {
            'type': 'integer',
            'minimum': 1,
            'messages': {
                'type': '会话ID必须为数字',
                'minimum': '会话ID必须大于0'
            }
        },
        'title': {
            'minLength': 1,
            'maxLength': 255,
            'messages': {
                'minLength': '会话标题不能为空',
                'maxLength': '会话标题不能超过255个字符'
            }
        },
        'status': {
            'enum': ['0', '1'],
            'messages': {
                'enum': '会话状态只能是0或1'
            }
        }
    }
)

# 添加消息验证规则
ValidationConfig.add_validation_config(
    'add_message',
    {
        'conversation_id': {
            'type': 'integer',
            'minimum': 1,
            'messages': {
                'type': '会话ID必须为数字',
                'minimum': '会话ID必须大于0'
            }
        },
        'role': {
            'enum': ['user', 'assistant', 'system'],
            'messages': {
                'enum': '角色只能是user、assistant或system'
            }
        },
        'seq': {
            'type': 'integer',
            'minimum': 0,
            'messages': {
                'type': '消息顺序必须为数字',
                'minimum': '消息顺序不能小于0'
            }
        },
        'contents': {
            'type': 'array',
            'minItems': 1,
            'messages': {
                'type': '消息内容必须为数组格式',
                'minItems': '消息内容不能为空'
            }
        }
    }
)

# 编辑消息验证规则
ValidationConfig.add_validation_config(
    'edit_message',
    {
        'message_id': {
            'type': 'integer',
            'minimum': 1,
            'messages': {
                'type': '消息ID必须为数字',
                'minimum': '消息ID必须大于0'
            }
        },
        'role': {
            'enum': ['user', 'assistant', 'system'],
            'allowNull': True,
            'messages': {
                'enum': '角色只能是user、assistant或system'
            }
        },
        'seq': {
            'type': 'integer',
            'minimum': 0,
            'allowNull': True,
            'messages': {
                'type': '消息顺序必须为数字',
                'minimum': '消息顺序不能小于0'
            }
        }
    }
)