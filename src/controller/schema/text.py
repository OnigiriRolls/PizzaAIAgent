schema = {
    "type": "object",
    "properties": {
        "text": {
            "type": "string",
            "minLength": 1,
            "pattern": r".*\S.*"
        },
    },
    "required": ["text"],
}
