class Model:
    def __init__(self, config=None):
        self.config = config or {}

    def predict(self, system, user):
        raise NotImplementedError("Метод predict должен быть реализован в подклассе")
