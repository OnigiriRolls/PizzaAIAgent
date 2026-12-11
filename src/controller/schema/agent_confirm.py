schema = {
    "type": "object",
    "properties": {
        "pending_id": {"type": "string", "minLength": 1},
        "thread_id": {"type": "string", "minLength": 1},
        "decision": {"type": "string", "enum": ["approve", "reject"]},
    },
    "required": ["pending_id", "thread_id", "decision"],
    "additionalProperties": False,
}
