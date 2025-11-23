class Model:
    def __init__(self, config=None):
        """
        Базовый класс модели.
        :param config: словарь с настройками (например, api_key, model и т.д.)
        """
        self.config = config or {}

    def predict(self, system, user):
        """
        Абстрактный метод предсказания.
        :param system: системное сообщение (роль system)
        :param user: сообщение пользователя (роль user)
        :return: результат модели
        """
        raise NotImplementedError("Метод predict должен быть реализован в подклассе")
