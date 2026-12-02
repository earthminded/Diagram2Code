class OrderService:
    """
    Сервис оформления и расчёта заказов
    """

    def __init__(self):
        self._customer: Customer # vis: -
        self.items: list # vis: +

    def addItem(self, item: OrderItem):
        """
        Добавляет позицию в заказ.
        """
        pass

    def calculateTotal(self) -> float:
        """
        Считает итоговую сумму заказа
        """
        pass
