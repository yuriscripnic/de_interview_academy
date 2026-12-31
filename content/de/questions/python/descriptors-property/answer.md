A descriptor is a class attribute whose type defines `__get__`/`__set__`
— the machinery behind `@property`, bound methods, `classmethod`,
`staticmethod`, and ORM column types:

```python
class Positive:
    def __set__(self, obj, value):
        if value <= 0:
            raise ValueError("must be > 0")
        obj.__dict__[self.name] = value
```

`@property` is just a descriptor with only a getter. Knowing this
explains validation-on-assignment and lazy-loaded attributes in
frameworks — a classic "explain how X actually works" question.
