import pytest

from models.records import Product, Shipment

pytestmark = pytest.mark.guard


def test_product_keeps_its_values_and_shows_them():
    product = Product("Lamp", 25, 2)
    assert (product.name, product.price, product.weight) == ("Lamp", 25, 2)
    assert repr(product) == "Product(name='Lamp', price=25, weight=2)"


def test_product_rejects_a_price_that_is_not_positive():
    product = Product("Lamp", 25, 2)
    with pytest.raises(ValueError):
        product.price = 0
    assert product.price == 25


def test_shipment_multiplies_weight_by_quantity_and_checks_quantity():
    shipment = Shipment(Product("Lamp", 25, 2), 4)
    assert shipment.total_weight() == 8
    with pytest.raises(ValueError):
        shipment.quantity = -1
