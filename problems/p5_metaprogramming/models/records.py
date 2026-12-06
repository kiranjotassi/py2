"""Catalog records.

Every number that must be positive gets the same check written out again, and
every class writes out its own text form.
"""


class Product:
    def __init__(self, name, price, weight):
        self.name = name
        self.price = price
        self.weight = weight

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        if value <= 0:
            raise ValueError("price must be positive")
        self._price = value

    @property
    def weight(self):
        return self._weight

    @weight.setter
    def weight(self, value):
        if value <= 0:
            raise ValueError("weight must be positive")
        self._weight = value

    def __repr__(self):
        return f"Product(name={self.name!r}, price={self.price!r}, weight={self.weight!r})"


class Shipment:
    def __init__(self, product, quantity):
        self.product = product
        self.quantity = quantity

    @property
    def quantity(self):
        return self._quantity

    @quantity.setter
    def quantity(self, value):
        if value <= 0:
            raise ValueError("quantity must be positive")
        self._quantity = value

    def total_weight(self):
        return self.product.weight * self.quantity
