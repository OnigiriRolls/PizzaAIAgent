import json

class DefaultResponse():
    def __init__(self):
        pass
    
    def set(self, message = None, data = None):
        self.message = message
        self.data = data
        return self

    def __str__(self) -> str:
        return json.dumps(self, default=lambda o: o.__dict__)
