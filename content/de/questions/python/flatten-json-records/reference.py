def _is_container(value):
    return isinstance(value, (dict, list))


def _flatten(value, prefix, out):
    if isinstance(value, dict) and value:
        for key, child in value.items():
            dotted = f"{prefix}.{key}" if prefix else str(key)
            _flatten(child, dotted, out)
    elif isinstance(value, list) and value and any(_is_container(item) for item in value):
        for index, child in enumerate(value):
            dotted = f"{prefix}.{index}" if prefix else str(index)
            _flatten(child, dotted, out)
    else:
        out[prefix] = value


def flatten_records(records):
    flattened = []
    for record in records:
        out = {}
        if record:
            for key, value in record.items():
                _flatten(value, str(key), out)
        flattened.append(out)
    return flattened
