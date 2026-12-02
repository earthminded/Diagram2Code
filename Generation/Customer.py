class Customer:
    """
    Класс клиента магазина
    Хранит основные данные покупателя
    """

    def __init__(self):
        self._customerId: int # vis: -
        self.fullName: str # vis: +
        self._loyaltyPoints: int # vis: #

    def addPoints(self, points: int):
        """
        Начисляет бонусы клиентам
        """
        pass
