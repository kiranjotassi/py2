import pytest

from models.meta import Positive, Proxy, Registered, auto_repr


def make_item_class():
    class Item:
        price = Positive()
        weight = Positive()

        def __init__(self, price, weight):
            self.price = price
            self.weight = weight

    return Item


def test_positive_keeps_a_separate_value_for_every_object():
    Item = make_item_class()
    lamp = Item(25, 2)
    desk = Item(140, 30)
    assert (lamp.price, lamp.weight) == (25, 2)
    assert (desk.price, desk.weight) == (140, 30)
    lamp.price = 30
    assert (lamp.price, desk.price) == (30, 140)


def test_positive_rejects_zero_and_negative_and_keeps_the_old_value():
    Item = make_item_class()
    lamp = Item(25, 2)
    with pytest.raises(ValueError):
        lamp.price = 0
    with pytest.raises(ValueError):
        lamp.weight = -1
    assert (lamp.price, lamp.weight) == (25, 2)


def test_positive_error_names_the_attribute_it_guards():
    Item = make_item_class()
    with pytest.raises(ValueError) as caught:
        Item(25, 0)
    assert str(caught.value) == "weight must be positive"
    with pytest.raises(ValueError) as caught:
        Item(-5, 2)
    assert str(caught.value) == "price must be positive"


def test_each_family_gets_its_own_empty_registry():
    class Exporter(Registered):
        pass

    class Importer(Registered):
        pass

    assert Exporter.registry == {}
    assert Importer.registry == {}
    assert Exporter.registry is not Importer.registry


def test_a_keyed_subclass_is_recorded_under_its_key():
    class Exporter(Registered):
        pass

    class Importer(Registered):
        pass

    class CsvExporter(Exporter, key="csv"):
        pass

    class JsonExporter(Exporter, key="json"):
        pass

    assert Exporter.registry == {"csv": CsvExporter, "json": JsonExporter}
    assert Importer.registry == {}


def test_a_subclass_without_a_key_is_not_recorded_but_its_children_can_be():
    class Exporter(Registered):
        pass

    class TextExporter(Exporter):
        pass

    class CsvExporter(TextExporter, key="csv"):
        pass

    assert Exporter.registry == {"csv": CsvExporter}
    assert TextExporter.registry is Exporter.registry


def test_a_key_used_twice_in_one_family_raises_value_error():
    class Exporter(Registered):
        pass

    class CsvExporter(Exporter, key="csv"):
        pass

    with pytest.raises(ValueError):

        class OtherCsvExporter(Exporter, key="csv"):
            pass

    assert Exporter.registry == {"csv": CsvExporter}


class Engine:
    def __init__(self):
        self.power = 90

    def launch(self, mode):
        return f"launched in {mode}"


def test_proxy_forwards_what_it_does_not_have_and_records_the_names():
    proxy = Proxy(Engine())
    assert proxy.forwarded == []
    assert proxy.power == 90
    assert proxy.launch("eco") == "launched in eco"
    assert proxy.forwarded == ["power", "launch"]


def test_proxy_raises_attribute_error_for_a_name_the_target_lacks():
    proxy = Proxy(Engine())
    with pytest.raises(AttributeError):
        proxy.wings
    assert proxy.forwarded == []


def test_auto_repr_shows_the_annotated_fields_in_order():
    @auto_repr
    class Point:
        x: int
        y: int
        label: str

        def __init__(self, x, y, label):
            self.x = x
            self.y = y
            self.label = label
            self.cached = None

    assert repr(Point(1, 2, "home")) == "Point(x=1, y=2, label='home')"
    assert Point.__name__ == "Point"
