
def merge(old, new):

    merged = old.copy()

    for key, value in new.items():
        if value and value != {} and value != []:
            merged[key] = value

    return merged
