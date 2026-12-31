def find_duplicates(items: list) -> list:
    seen: set = set()
    reported: set = set()
    duplicates: list = []
    for item in items:
        if item in seen:
            if item not in reported:
                reported.add(item)
                duplicates.append(item)
        else:
            seen.add(item)
    return duplicates
