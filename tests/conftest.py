import pytest

from god_framework.models import CapabilityDefinition, SourceMetadata


@pytest.fixture
def source():
    return SourceMetadata(kind="internal", license="Apache-2.0")


@pytest.fixture
def capability_factory(source):
    def make(identifier: str, dependencies: list[str] | None = None):
        return CapabilityDefinition(
            id=identifier,
            name=identifier.replace("-", " ").title(),
            description="A test capability.",
            version="0.1.0",
            type="skill",
            source=source,
            dependencies=dependencies or [],
        )

    return make
