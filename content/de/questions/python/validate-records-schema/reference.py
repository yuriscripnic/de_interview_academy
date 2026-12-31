def _matches_type(value, expected):
    if expected == "bool":
        return isinstance(value, bool)
    if expected == "int":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "float":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "str":
        return isinstance(value, str)
    return False


def validate_records(records, schema):
    valid = []
    errors = []
    for index, record in enumerate(records):
        reasons = []
        for field, spec in schema.items():
            expected = spec["type"]
            if field not in record:
                if spec.get("required", False):
                    reasons.append(f"missing:{field}")
                continue
            value = record[field]
            if not _matches_type(value, expected):
                reasons.append(f"type:{field}:{expected}")
                continue
            if expected in ("int", "float"):
                if "min" in spec and value < spec["min"]:
                    reasons.append(f"range:{field}")
                elif "max" in spec and value > spec["max"]:
                    reasons.append(f"range:{field}")
            if expected == "str" and "min_length" in spec:
                if len(value) < spec["min_length"]:
                    reasons.append(f"min_length:{field}")
        if reasons:
            errors.append({"index": index, "reasons": reasons})
        else:
            valid.append(record)
    return {"valid": valid, "errors": errors}
