from collections.abc import Iterable, Mapping


def as_set(
    items: Iterable[Mapping[str, object]], *keys: str
) -> set[tuple[object, ...]]:
    """Keep only the given keys of each item, to compare lists in any order.

    The API does not sort these lists, so tests compare them as sets.
    Each item becomes a tuple, because a set cannot hold dicts (they can change, so
    they cannot be hashed). Duplicates disappear in a set: check the length
    separately when it matters.
    """
    return {tuple(item[key] for key in keys) for item in items}
