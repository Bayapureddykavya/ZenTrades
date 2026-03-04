
def diff(old, new):
    changes = {}
    for key in new:
        if old.get(key) != new.get(key):
            changes[key] = {"old": old.get(key), "new": new.get(key)}
    return changes
