schema = {
    "type": "object",
    "properties": {
        "message": {"type": "string", "minLength": 1, "pattern": r".*\S.*"},
    },
    "required": ["message"],
}
