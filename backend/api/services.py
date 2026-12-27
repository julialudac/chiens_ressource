from collections.abc import Sequence

from api.models import Availability, Pair, PairTrait, Trait
from api.repositories import PairRepository, TraitRepository
from api.schemas import (
    AvailabilityBase,
    PairCreate,
    PairPublic,
    PairTraitCreate,
    PairTraitPublic,
    PairUpdate,
    TraitPublic,
)


class InvalidTraitsError(Exception):
    """Raised when a pair is created with invalid traits (duplicate or unknown)."""


class PairNotFoundError(Exception):
    """Raised when no pair has the requested ID."""


def _to_pair_public(pair: Pair) -> PairPublic:
    return PairPublic(
        **pair.model_dump(),
        traits=[
            PairTraitPublic(**pair_trait.trait.model_dump(), note=pair_trait.note)
            for pair_trait in pair.pair_traits
        ],
        availabilities=[
            AvailabilityBase.model_validate(slot) for slot in pair.availabilities
        ],
    )


class PairService:
    def __init__(
        self, pair_repository: PairRepository, trait_repository: TraitRepository
    ) -> None:
        self.pair_repository = pair_repository
        self.trait_repository = trait_repository

    def create(self, pair_req: PairCreate) -> PairPublic:
        """Add a pair with optional traits and availabilities and return it as a public schema."""
        pair = Pair(
            **pair_req.model_dump(exclude={"traits", "availabilities"}),
            pair_traits=self._build_pair_traits(pair_req.traits),
            availabilities=self._build_availabilities(pair_req.availabilities),
        )
        return _to_pair_public(self.pair_repository.save(pair))

    def list_all(self) -> list[PairPublic]:
        return [_to_pair_public(pair) for pair in self.pair_repository.list_all()]

    def get_by_id(self, pair_id: int) -> PairPublic:
        return _to_pair_public(self._get_existing_pair(pair_id))

    def update(self, pair_id: int, pair_req: PairUpdate) -> PairPublic:
        """Change only the fields sent in the request and return the updated pair.

        If traits or availabilities are sent, they replace the current ones.
        Everything is checked before the pair is changed.
        """
        pair = self._get_existing_pair(pair_id)
        new_pair_traits = (
            self._build_pair_traits(pair_req.traits)
            if pair_req.traits is not None
            else None
        )

        pair.sqlmodel_update(
            pair_req.model_dump(
                exclude_unset=True, exclude={"traits", "availabilities"}
            )
        )
        if new_pair_traits is not None:
            pair.pair_traits = new_pair_traits
        if pair_req.availabilities is not None:
            pair.availabilities = self._build_availabilities(pair_req.availabilities)
        return _to_pair_public(self.pair_repository.save(pair))

    def delete(self, pair_id: int) -> None:
        """Delete the pair and its trait links, but keep the traits themselves."""
        pair = self._get_existing_pair(pair_id)
        self.pair_repository.delete(pair)

    def _get_existing_pair(self, pair_id: int) -> Pair:
        pair = self.pair_repository.get_by_id(pair_id)
        if pair is None:
            raise PairNotFoundError(f"No pair with ID {pair_id}.")
        return pair

    def _validate_requested_traits_and_get_them(
        self, trait_ids: list[int]
    ) -> dict[int | None, Trait]:
        """Return the requested traits by id, or raise if a trait is duplicated or unknown."""
        # - no duplicate trait IDs?
        if len(trait_ids) > len(set(trait_ids)):
            raise InvalidTraitsError("Duplicate trait IDs are not allowed.")
        # - all trait IDs exist in the database? If not show which ones are invalid
        existing_traits_for_those_ids: Sequence[Trait] = (
            self.trait_repository.list_by_ids(trait_ids)
        )
        traits_by_id: dict[int | None, Trait] = {
            trait.id: trait for trait in existing_traits_for_those_ids
        }
        unknown_ids = set(trait_ids) - traits_by_id.keys()
        if unknown_ids:
            raise InvalidTraitsError(f"Unknown trait IDs: {sorted(unknown_ids)}")
        return traits_by_id

    def _build_pair_traits(self, traits_req: list[PairTraitCreate]) -> list[PairTrait]:
        """Check the requested traits and build the links to attach to a pair."""
        trait_ids = [trait_req.trait_id for trait_req in traits_req]
        traits_by_id = self._validate_requested_traits_and_get_them(trait_ids)
        return [
            PairTrait(trait=traits_by_id[trait_req.trait_id], note=trait_req.note)
            for trait_req in traits_req
        ]

    @staticmethod
    def _build_availabilities(
        availabilities_req: list[AvailabilityBase],
    ) -> list[Availability]:
        """Build the availability rows to attach to a pair (already validated by the schema)."""
        return [
            Availability(day=avail_req.day, period=avail_req.period)
            for avail_req in availabilities_req
        ]


class TraitService:
    def __init__(self, trait_repository: TraitRepository) -> None:
        self.trait_repository = trait_repository

    def list_all(self) -> list[TraitPublic]:
        return [
            TraitPublic.model_validate(trait)
            for trait in self.trait_repository.list_all()
        ]
