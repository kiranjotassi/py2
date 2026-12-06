# P5 — Metaprogramming

**Suggested time:** 20 minutes · **Worth:** 20 points

## Context

`models/records.py` writes the same "must be positive" check out by hand for every
number, and every class spells out its own text form. The team wants building blocks
that do this work when a class is defined, so a new class only has to declare what it
needs. `models/meta.py` holds placeholders for four of them.

## Requirements

1. `Positive` is declared in a class body, as `price = Positive()`. From then on,
   every object of that class has its own `price`.
   - Assigning a value greater than zero stores it; reading the attribute returns it.
   - Assigning zero or a negative value raises `ValueError` and leaves the stored
     value as it was. The message is the attribute's name followed by
     ` must be positive`, for example `price must be positive`. `Positive` is never
     told the name: it is declared with no arguments.
2. `Registered` is a base class for families of classes that are looked up by a key.
   - A class that inherits directly from `Registered` starts a family and gets a
     `registry` dictionary of its own, empty at first.
   - A class further down the family may be given a key in its class statement,
     `class CsvExporter(Exporter, key="csv"):`. It is then recorded in its family's
     `registry` under that key, with no other step.
   - A class in the family with no key is not recorded. Classes below it can be.
   - Using a key that its family has already recorded raises `ValueError`, and the
     class is not recorded.
3. `Proxy(target)` stands in for `target`.
   - Reading an attribute the proxy does not have itself returns `target`'s attribute
     of that name. Methods of `target` can be called through the proxy this way.
   - `proxy.forwarded` is a list of the names passed on to `target` so far, in order.
   - A name `target` does not have either raises `AttributeError` and is not added to
     `forwarded`.
4. `auto_repr` is used as `@auto_repr` on a class. From then on, `repr()` of an
   object of that class is built from the fields the class annotates, in the order
   they are annotated: `Point(x=1, y=2, label='home')`. Attributes that are not
   annotated are left out. The decorated class is still the same class, with the
   same name.
5. Everything in `models/records.py` must keep working, unchanged.

## Example

```python
class Exporter(Registered):
    pass

class CsvExporter(Exporter, key="csv"):
    pass

print(Exporter.registry)       # {'csv': <class '__main__.CsvExporter'>}

@auto_repr
class Item:
    name: str
    price: int
    price = Positive()

    def __init__(self, name, price):
        self.name = name
        self.price = price

print(repr(Item("Lamp", 25)))  # Item(name='Lamp', price=25)
Item("Lamp", 0)                # ValueError: price must be positive
```

## Running the tests

From this folder: `python -m pytest`. `tests/test_requirements.py` is what scores;
`tests/test_existing.py` covers behavior that already works and must keep working.
