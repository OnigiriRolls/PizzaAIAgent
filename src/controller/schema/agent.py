schema = {
    "type": "object",
    "properties": {
        "message": {
            "type": "string",
            "minLength": 1,
            "pattern": r".*\S.*",
            "description": "Message sent to the IT asset assistant.",
        }
    },
    "required": ["message"],
    "additionalProperties": False,
}
