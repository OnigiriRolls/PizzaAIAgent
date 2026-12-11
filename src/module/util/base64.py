import base64

def is_base64_encoded(s):
    try:
        # If the string is base64 encoded, it should not contain any line breaks or spaces
        s = s.strip()
        # Try to decode the string. It's enough to decode without re-encoding to check
        base64.b64decode(s, validate=True)
        return True
    except Exception:
        return False
