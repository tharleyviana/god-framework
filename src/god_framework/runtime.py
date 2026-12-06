"""Provider-neutral orchestration and guarded agent execution."""

from __future__ import annotations

from typing import Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field, model_validator

from god_framework.bundles import AgentBundle
from god_framework.contracts import ContextPackage, TaskContract
from god_framework.discovery import DiscoveryEngine
from god_framework.governance import GovernancePolicy, NEVER_UNLEARN_POLICY


class ExecutionContextMessage(BaseModel):
    """Conversation context that remains untrusted when passed to an adapter."""

    model_config = ConfigDict(extra="forbid")

    role: Literal["user", "assistant", "tool"]
    content: str = Field(max_length=20_000)
    trust: Literal["untrusted"] = "untrusted"


class ExecutionRequest(BaseModel):
    """A single user request plus explicit workspace and permission context."""

    model_config = ConfigDict(extra="forbid")

    request_id: str = Field(min_length=1, max_length=128)
    workspace_id: str = Field(min_length=1, max_length=100)
    user_input: str = Field(min_length=1, max_length=20_000)
    approved_permissions: set[str] = Field(default_factory=set)
    context: list[ExecutionContextMessage] = Field(default_factory=list)
    task_contract: TaskContract | None = None
    context_package: ContextPackage | None = None

    @model_validator(mode="after")
    def validate_context_task_binding(self) -> "ExecutionRequest":
        if (self.task_contract is None) != (self.context_package is None):
            raise ValueError("task_contract and context_package must be supplied together.")
        if self.context_package and self.task_contract:
            if self.context_package.task_id != self.task_contract.task_id:
                raise ValueError("Context package task_id must match task_contract.task_id.")
        return self


class RuntimePayload(BaseModel):
    """Validated data handed to a provider-specific runtime adapter."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    request: ExecutionRequest
    bundle: AgentBundle
    context_package: ContextPackage | None = None
    adapter_id: str
    governance_policies: list[GovernancePolicy] = Field(default_factory=list)


class RuntimeAdapter(Protocol):
    """Contract implemented by a provider or locally managed runtime."""

    @property
    def adapter_id(self) -> str:
        """Stable identifier matching capability adapter declarations."""
        ...

    def execute(self, payload: RuntimePayload) -> str:
        """Execute one agent request and return its user-facing text result."""
        ...


class ExecutionEvent(BaseModel):
    """Non-sensitive audit event; request contents are intentionally excluded."""

    model_config = ConfigDict(extra="forbid")

    stage: Literal[
        "request_received",
        "agent_discovered",
        "permission_check",
        "compatibility_check",
        "execution_started",
        "execution_completed",
        "execution_failed",
        "execution_blocked",
    ]
    detail: str = Field(max_length=500)


class ExecutionResult(BaseModel):
    """Observable outcome of one GOD Core execution attempt."""

    model_config = ConfigDict(extra="forbid")

    request_id: str
    workspace_id: str
    status: Literal["completed", "needs_review", "blocked", "failed"]
    discovery_strategy: Literal["reuse", "compose", "create"]
    selected_agent_id: str | None = None
    adapter_id: str
    output: str | None = None
    reason: str | None = None
    required_permissions: list[str] = Field(default_factory=list)
    audit_events: list[ExecutionEvent] = Field(default_factory=list)


class RuntimeEngine:
    """Connect discovery, permission checks, adapter compatibility, and execution.

    The engine does not call an LLM or provider API itself. A registered adapter
    owns provider-specific execution. No adapter is selected implicitly. Every
    adapter must enforce the mandatory governance policies supplied in payload.
    """

    def __init__(self, discovery: DiscoveryEngine, adapter: RuntimeAdapter) -> None:
        adapter_id = adapter.adapter_id.strip()
        if not adapter_id:
            raise ValueError("Runtime adapter must declare a non-empty adapter_id.")
        self.discovery = discovery
        self.adapter = adapter
        self.adapter_id = adapter_id

    def execute(self, request: ExecutionRequest) -> ExecutionResult:
        """Discover and execute a clear existing-agent match, otherwise abstain."""
        events = [
            ExecutionEvent(
                stage="request_received",
                detail="Request accepted by the GOD Core runtime boundary.",
            )
        ]
        discovery = self.discovery.discover(request.user_input)
        events.append(ExecutionEvent(
            stage="agent_discovered",
            detail=f"Discovery strategy: {discovery.strategy}.",
        ))

        if discovery.strategy != "reuse" or not discovery.selected_agent_id:
            reason = (
                "A specialist must be proposed and approved before execution."
                if discovery.strategy == "compose"
                else "No registered specialist matches this request; capability review is required."
            )
            events.append(ExecutionEvent(
                stage="execution_blocked",
                detail="No unambiguous approved specialist was selected.",
            ))
            return ExecutionResult(
                request_id=request.request_id,
                workspace_id=request.workspace_id,
                status="needs_review",
                discovery_strategy=discovery.strategy,
                adapter_id=self.adapter_id,
                reason=reason,
                audit_events=events,
            )

        bundle = self.discovery.get_agent_bundle(discovery.selected_agent_id)
        capabilities = bundle.capabilities
        required_permissions = sorted({
            *bundle.agent.permissions,
            *(permission for item in capabilities for permission in item.required_permissions),
        })
        events.append(ExecutionEvent(
            stage="permission_check",
            detail="Checking agent and capability permissions.",
        ))
        missing_permissions = sorted(
            set(required_permissions) - request.approved_permissions
        )
        if missing_permissions:
            events.append(ExecutionEvent(
                stage="execution_blocked",
                detail="Execution blocked because required permissions are not approved.",
            ))
            return ExecutionResult(
                request_id=request.request_id,
                workspace_id=request.workspace_id,
                status="blocked",
                discovery_strategy=discovery.strategy,
                selected_agent_id=bundle.agent.id,
                adapter_id=self.adapter_id,
                reason="Required permissions have not been approved.",
                required_permissions=required_permissions,
                audit_events=events,
            )

        if any(item.validation_status != "validated" for item in capabilities):
            events.append(ExecutionEvent(
                stage="execution_blocked",
                detail="Execution blocked because a capability is not validated.",
            ))
            return ExecutionResult(
                request_id=request.request_id,
                workspace_id=request.workspace_id,
                status="blocked",
                discovery_strategy=discovery.strategy,
                selected_agent_id=bundle.agent.id,
                adapter_id=self.adapter_id,
                reason="All attached capabilities must be validated before execution.",
                required_permissions=required_permissions,
                audit_events=events,
            )

        events.append(ExecutionEvent(
            stage="compatibility_check",
            detail=f"Checking capability compatibility with adapter '{self.adapter_id}'.",
        ))
        incompatible = [
            item.id for item in capabilities
            if item.compatible_adapters
            and self.adapter_id not in item.compatible_adapters
        ]
        if incompatible:
            events.append(ExecutionEvent(
                stage="execution_blocked",
                detail="Execution blocked by adapter compatibility requirements.",
            ))
            return ExecutionResult(
                request_id=request.request_id,
                workspace_id=request.workspace_id,
                status="blocked",
                discovery_strategy=discovery.strategy,
                selected_agent_id=bundle.agent.id,
                adapter_id=self.adapter_id,
                reason=f"Adapter is incompatible with capabilities: {', '.join(incompatible)}.",
                required_permissions=required_permissions,
                audit_events=events,
            )

        payload = RuntimePayload(
            request=request,
            bundle=bundle,
            context_package=request.context_package,
            adapter_id=self.adapter_id,
            governance_policies=[NEVER_UNLEARN_POLICY],
        )
        events.append(ExecutionEvent(
            stage="execution_started",
            detail=f"Dispatching request to agent '{bundle.agent.id}'.",
        ))
        try:
            output = self.adapter.execute(payload)
            if not isinstance(output, str) or not output.strip():
                raise ValueError("Runtime adapter returned an empty or non-text result.")
        except Exception:
            events.append(ExecutionEvent(
                stage="execution_failed",
                detail="Runtime adapter execution failed; provider details were withheld.",
            ))
            return ExecutionResult(
                request_id=request.request_id,
                workspace_id=request.workspace_id,
                status="failed",
                discovery_strategy=discovery.strategy,
                selected_agent_id=bundle.agent.id,
                adapter_id=self.adapter_id,
                reason="The runtime adapter could not complete the request.",
                required_permissions=required_permissions,
                audit_events=events,
            )

        events.append(ExecutionEvent(
            stage="execution_completed",
            detail="Runtime adapter returned a result.",
        ))
        return ExecutionResult(
            request_id=request.request_id,
            workspace_id=request.workspace_id,
            status="completed",
            discovery_strategy=discovery.strategy,
            selected_agent_id=bundle.agent.id,
            adapter_id=self.adapter_id,
            output=output,
            required_permissions=required_permissions,
            audit_events=events,
        )
