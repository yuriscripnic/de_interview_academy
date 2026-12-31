Method resolution follows the **C3 linearization** — a deterministic
order (`Cls.__mro__`) that keeps subclasses before parents and preserves
left-to-right declaration order. `super()` follows the MRO, not "the
parent": in mixins it means *the next class in collaboration*, which is
why cooperative mixins call `super().__init__()` everywhere.
