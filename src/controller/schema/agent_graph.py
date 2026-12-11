schema = {
    "type": "object",
    "properties": {
        "thread_id": {
            "type": "string",
            "minLength": 1,
            "pattern": r".*\S.*",
            "description": "Unique identifier of the conversation.",
        },
        "message": {
            "type": "string",
            "minLength": 1,
            "pattern": r".*\S.*",
            "description": "Message sent by the user.",
        },
    },
    "required": ["thread_id", "message"],
    "additionalProperties": False,
}
