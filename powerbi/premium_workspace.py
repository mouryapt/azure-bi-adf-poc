from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


class WorkspaceMode(Enum):
    PRO = "PRO"
    PREMIUM = "PREMIUM"
    PREMIUM_PER_USER = "PREMIUM_PER_USER"
    FABRIC = "FABRIC"


class DeploymentStage(Enum):
    DEVELOPMENT = "DEVELOPMENT"
    TEST = "TEST"
    PRODUCTION = "PRODUCTION"


class CapacityStatus(Enum):
    ACTIVE = "ACTIVE"
    SUSPENDED = "SUSPENDED"
    RESUMING = "RESUMING"
    PAUSED = "PAUSED"


class RefreshPolicy(Enum):
    SCHEDULED = "SCHEDULED"
    ON_DEMAND = "ON_DEMAND"
    INCREMENTAL = "INCREMENTAL"
    STREAMING = "STREAMING"


@dataclass
class WorkspaceCapacity:
    capacity_id: str
    capacity_sku: str
    status: CapacityStatus
    workspace_mode: WorkspaceMode

    @property
    def is_premium(self) -> bool:
        return self.workspace_mode in (WorkspaceMode.PREMIUM, WorkspaceMode.PREMIUM_PER_USER)

    @property
    def is_fabric(self) -> bool:
        return self.workspace_mode == WorkspaceMode.FABRIC

    @property
    def is_active(self) -> bool:
        return self.status == CapacityStatus.ACTIVE

    @property
    def is_suspended(self) -> bool:
        return self.status == CapacityStatus.SUSPENDED


@dataclass
class DeploymentPipeline:
    pipeline_id: str
    pipeline_name: str
    is_production_ready: bool
    _stages: Dict[str, DeploymentStage] = field(default_factory=dict)

    def _add_stage(self, stage_id: str, stage: DeploymentStage) -> None:
        self._stages[stage_id] = stage

    @property
    def has_dev_stage(self) -> bool:
        return DeploymentStage.DEVELOPMENT in self._stages.values()

    @property
    def has_test_stage(self) -> bool:
        return DeploymentStage.TEST in self._stages.values()

    @property
    def has_prod_stage(self) -> bool:
        return DeploymentStage.PRODUCTION in self._stages.values()

    @property
    def is_complete(self) -> bool:
        return self.has_dev_stage and self.has_test_stage and self.has_prod_stage


@dataclass
class PremiumWorkspaceManager:
    manager_id: str
    _capacities: Dict[str, WorkspaceCapacity] = field(default_factory=dict)
    _pipelines: Dict[str, DeploymentPipeline] = field(default_factory=dict)

    def register_capacity(self, capacity: WorkspaceCapacity) -> None:
        if capacity.capacity_id in self._capacities:
            raise ValueError(f"Capacity {capacity.capacity_id} already registered")
        self._capacities[capacity.capacity_id] = capacity

    def get_capacity(self, capacity_id: str) -> Optional[WorkspaceCapacity]:
        return self._capacities.get(capacity_id)

    def add_pipeline(self, pipeline: DeploymentPipeline) -> None:
        if pipeline.pipeline_id in self._pipelines:
            raise ValueError(f"Pipeline {pipeline.pipeline_id} already registered")
        self._pipelines[pipeline.pipeline_id] = pipeline

    @property
    def active_capacities(self) -> List[WorkspaceCapacity]:
        return [c for c in self._capacities.values() if c.is_active]

    @property
    def suspended_capacities(self) -> List[WorkspaceCapacity]:
        return [c for c in self._capacities.values() if c.is_suspended]

    @property
    def production_ready_pipelines(self) -> List[DeploymentPipeline]:
        return [p for p in self._pipelines.values() if p.is_production_ready]

    @property
    def summary(self) -> dict:
        return {
            "manager_id": self.manager_id,
            "total_capacities": len(self._capacities),
            "active_capacities": len(self.active_capacities),
            "suspended_capacities": len(self.suspended_capacities),
            "total_pipelines": len(self._pipelines),
            "production_ready_pipelines": len(self.production_ready_pipelines),
        }
