"""Deterministic preparation of explicitly supplied task context."""

from collections.abc import Sequence

from god_framework.contracts import (
    ContextItem,
    ContextPackage,
    TaskContract,
)


_TRUST_RANK = {
    "trusted_system": 0,
    "user_provided": 1,
    "derived": 2,
    "external_untrusted": 3,
}


class ContextIntelligence:
    """Build a task-scoped context package without retrieving external sources.

    This component only organizes items already supplied by the caller. It does
    not access files, services, databases, or connectors, and it does not grant
    authorization to retrieve any referenced source.
    """

    def build(
        self,
        *,
        task: TaskContract,
        context_id: str,
        items: Sequence[ContextItem],
        excluded_item_ids: Sequence[str] = (),
    ) -> ContextPackage:
        """Create a package whose trust is conservatively derived from its items."""
        item_ids = [item.item_id for item in items]
        if len(item_ids) != len(set(item_ids)):
            raise ValueError("Context item identifiers must be unique.")

        excluded = list(excluded_item_ids)
        if any(not item_id.strip() for item_id in excluded):
            raise ValueError("Excluded item identifiers must not be blank.")
        if len(excluded) != len(set(excluded)):
            raise ValueError("Excluded item identifiers must be unique.")

        unknown_exclusions = set(excluded) - set(item_ids)
        if unknown_exclusions:
            raise ValueError("Every excluded item identifier must refer to a supplied item.")

        excluded_set = set(excluded)
        selected_items = [item for item in items if item.item_id not in excluded_set]
        source_references = list(dict.fromkeys(
            item.source_reference for item in selected_items
        ))
        package_trust = (
            max(
                selected_items,
                key=lambda item: _TRUST_RANK[item.trust_classification],
            ).trust_classification
            if selected_items
            else "external_untrusted"
        )

        return ContextPackage(
            context_id=context_id,
            task_id=task.task_id,
            items=selected_items,
            excluded_items=excluded,
            source_references=source_references,
            trust_classification=package_trust,
        )
