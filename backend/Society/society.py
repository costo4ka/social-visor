import json
import re


class Society:
    def __init__(self, model, description):
        self.model = model
        self.agents = None
        self.reactions = []
        self.channel = None
        self.message = None
        self.description = description


        # Есть запрос пользователя по теме создания искусственного сообщества: 'description'. Нужно вычленить характеристику этого сообщества и размер. Выдай ответ списком только в json формате вида {'prompt':'', 'scale':}. prompt - это характеристика сообщества без информации о размере создаваемого сообщества. sale - размер сообщества числом, если пользователь вписывает диапазон значений, впиши среднее значение, если нет никаких данных верни null
        # {"prompt": "description", "scale": None}
        new_description = self.model.predict(
            system="Есть запрос пользователя по теме создания искусственного сообщества.",
            user=(f"Описание сообщества: '{self.description}'. "
            "Нужно вычленить характеристику этого сообщества и размер. "
            "Выдай ответ списком только в json формате вида {\"prompt\":\"\", \"scale\":...}. "
            "prompt - это характеристика сообщества без информации о размере создаваемого сообщества. "
            "scale - размер сообщества числом, если пользователь вписывает диапазон значений, впиши среднее значение, "
            "если нет никаких данных верни None")
        )
        match = re.search(r'\{.*\}', new_description, re.DOTALL)
        if match:
            json_str = match.group(0)
            json_str = json_str.replace("'", '"')
            new_description = json.loads(json_str)
        else:
            new_description = {"prompt": self.description, "scale": 100}

        if new_description.get('scale') is None:
            new_description['scale'] = 100
        if new_description['scale'] > 500:
            new_description['scale'] = 500

        # Создай список размера {new_description['scale']} из персонажей с разными личностями и поведенческими паттернами по описанию '{new_description['prompt']}'. Верни json список формата [{'id':1, 'personality':'Петров Антон, 20 лет, учится в вузе на дизайнера', 'pattern':'семьянин, любит яркую одежду', 'trust_id':5, 'trust_percent':20},  ]. trust_id - id персонажа из списка которому доверяет текущий персонаж, trust_percent - процент доверия строго от 0 до 100
        # [{'id':1, 'personality':'Петров Антон, 20 лет, учится в вузе на дизайнера', 'pattern':'семьянин, любит яркую одежду', 'trust_id':5, 'trust_percent':20},  ]
        s = self.model.predict(
            system="Создание списка персонажей для искусственного общества.",
            user=(f"Создай список размера {new_description['scale']} из персонажей с разными личностями и поведенческими "
            f"паттернами по описанию '{new_description['prompt']}'. "
            "Верни json список формата [{'id':1, 'personality':'Петров Антон, 20 лет, учится в вузе на дизайнера', 'pattern':'семьянин, любит яркую одежду', 'trust_id':5, 'trust_percent':20},  ]. "
            "trust_id - id персонажа из списка которому доверяет текущий персонаж, "
            "trust_percent - процент доверия строго от 0 до 100")
        )

        match = re.search(r'\[.*?\]', s, re.DOTALL)
        if match:
            array_str = match.group(0)
            array_str = array_str.replace("'", '"')
            self.agents = json.loads(array_str)
        else:
            self.agents = []


    def _react(self, group):
        # Есть массив людей - {self.agents}, рекламное сообщение - '{message}' и платформа, на которой размещено сообщение - {channel}. Нужно вернуть только массив формата json вида [10, 20, ..., 80], где каждый элемент - это реакция персонажа на рекламное сообщение строго от 0 до 100, где 0-сообщение никак не пересекается с интересами персонажа и не может заинтересовать его, а 100-полностью соответствует интересам и актуально для него. Анализируй основываясь на параметрах personality и pattern, так же учитывай платформу, на которой размещено сообщение, предположи, пользуется ли персонаж этим источником?
        r_json = self.model.predict(
            system="Симуляция реакции общества на рекламное сообщение.",
            user=(f"Есть массив людей - {group}, рекламное сообщение - '{self.message}' и платформа, на которой размещено сообщение - {self.channel}. "
            "Нужно вернуть только массив формата json вида [10, 20, ..., 80], где каждый элемент - это реакция персонажа на рекламное сообщение "
            "строго от 0 до 100, где 0-сообщение никак не пересекается с интересами персонажа и не может заинтересовать его, а 100-полностью соответствует "
            "интересам и актуально для него. Анализируй основываясь на параметрах personality и pattern, так же учитывай платформу, на которой размещено сообщение, предположи, "
            "пользуется ли персонаж этим источником")
        )
        r = 0
        match = re.search(r'\[.*?\]', r_json, re.DOTALL)
        if match:
            array_str = match.group(0)
            array_str = array_str.replace("'", '"')
            r = json.loads(array_str)
        else:
            r = []
        return r


    def _calc_dependency(self):
        for i in range(min(len(self.agents), len(self.reactions))):
            R1 = self.reactions[i]
            R2 = self.agents[self.agents[i]['trust_id'] - 1]['trust_percent']
            k_norm = self.agents[i]['trust_percent'] / 100

            self.reactions[i] = R1 * (1 - k_norm) + R2 * k_norm


    def simulate(self, message, channel, chunk_size=100):
        self.message = message
        self.channel = channel
        if not self.agents:
            return
        chunks = [self.agents[i:i + chunk_size] for i in range(0, len(self.agents), chunk_size)]
        for chunk in chunks:
            r = self._react(chunk)
            self.reactions.extend(r)

        self._calc_dependency()


    def _recommendations(self, avg_react):
       # Есть рекламное сообщение '{self.message}', платформа, на которой размещено сообщение - {self.channel}, описание предполагаемого общества, для которого это сообщение размещено - '{self.description}' и одна метрика - {avg_react} средняя оценка этого общества на сообщение - 100. Ты должен дать рекомендации по улучшению метрики, что можно изменить в тексте или в платформе для размещения. Проанализируй все данные и выдай ответ в 3-4 пунктах в формате json формата ['1. ...', '2. ...', ...]
       r_json = self.model.predict(
           system="Генерация рекомендаций по улучшению реакции общества на рекламное сообщение.",
           user=(f"Есть рекламное сообщение '{self.message}', платформа, на которой размещено сообщение - {self.channel}, "
           f"описание предполагаемого общества, для которого это сообщение размещено - '{self.description}' и одна метрика - {avg_react} "
           f"средняя оценка этого общества на сообщение - 100. Ты должен дать рекомендации по улучшению метрики, "
           f"что можно изменить в тексте или в платформе для размещения. Проанализируй все данные и выдай ответ в 3-4 пунктах в "
           f"формате json формата ['1. ...', '2. ...', ...]")
       )
       r = 0
       match = re.search(r'\[.*?\]', r_json, re.DOTALL)
       if match:
           array_str = match.group(0)
           array_str = array_str.replace("'", '"')
           r = json.loads(array_str)
       else:
           r = []
       return r


    def get_metrics(self):
        if not self.reactions:
            return 0, []
        avg_react = sum(self.reactions) / len(self.reactions)
        rec = self._recommendations(avg_react)
        return avg_react, rec


    def get_society(self):
        return self.agents
