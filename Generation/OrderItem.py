class OrderItem:
    """
    Связывает количество и цену
    """

    def __init__(self):
        self.count: int # vis: +
        self.unitPrice: float # vis: +

    def getSubtotal(self) -> float:
        """
        Возвращает стоимость позиции с учётом количества
        """
        pass
