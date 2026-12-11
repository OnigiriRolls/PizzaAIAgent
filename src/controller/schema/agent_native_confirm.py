schema = {
    "type": "object",
    "properties": {
        "thread_id": {
            "type": "string",
            "minLength": 1,
        },
        "tool_call_id": {
            "type": "string",
            "minLength": 1,
        },
        "decision": {
            "type": "string",
            "enum": ["approve", "reject"],
        },
    },
    "required": [
        "thread_id",
        "tool_call_id",
        "decision",
    ],
    "additionalProperties": False,
}
