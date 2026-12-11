class BaseController:
    def register(self, app, *args):
        raise NotImplementedError("Controllers must implement the register method.")
    
