from collections.abc import Sequence

from sqlmodel import Session

from api.models import Pair, PairTrait, Trait
from api.repositories import add_pair, list_pairs, list_traits, list_traits_by_ids
from api.schemas import PairCreate, PairPublic, PairTraitPublic, TraitPublic


class InvalidTraitsError(Exception):
    """Raised when a pair is created with invalid traits (duplicate or unknown)."""


def _to_pair_public(pair: Pair) -> PairPublic:
    return PairPublic(
        **pair.model_dump(),
        traits=[
            PairTraitPublic(**pair_trait.trait.model_dump(), note=pair_trait.note)
            for pair_trait in pair.pair_traits
        ],
    )


def _validate_requested_traits_and_get_them(
    session: Session, trait_ids: list[int]
) -> dict[int | None, Trait]:
    """Return the requested traits by id, or raise if a trait is duplicated or unknown."""
    # - no duplicate trait IDs?
    if len(trait_ids) > len(set(trait_ids)):
        raise InvalidTraitsError("Duplicate trait IDs are not allowed.")
    # - all trait IDs exist in the database? If not show which ones are invalid
    existing_traits_for_those_ids: Sequence[Trait] = list_traits_by_ids(
        session, trait_ids
    )
    traits_by_id: dict[int | None, Trait] = {
        trait.id: trait for trait in existing_traits_for_those_ids
    }
    unknown_ids = set(trait_ids) - traits_by_id.keys()
    if unknown_ids:
        raise InvalidTraitsError(f"Unknown trait IDs: {sorted(unknown_ids)}")
    return traits_by_id


def create_pair(session: Session, pair_req: PairCreate) -> PairPublic:
    """Add a pair with optional traits and return it as a public schema."""

    trait_ids: list[int] = [trait_req.trait_id for trait_req in pair_req.traits]
    traits_by_id = _validate_requested_traits_and_get_them(session, trait_ids)

    pair = Pair(
        **pair_req.model_dump(exclude={"traits"}),
        pair_traits=[
            PairTrait(trait=traits_by_id[trait_req.trait_id], note=trait_req.note)
            for trait_req in pair_req.traits
        ],
    )
    pair = add_pair(session, pair)

    return _to_pair_public(pair)


def read_pairs(session: Session) -> list[PairPublic]:
    return [_to_pair_public(pair) for pair in list_pairs(session)]


def read_traits(session: Session) -> list[TraitPublic]:
    return [TraitPublic.model_validate(trait) for trait in list_traits(session)]
