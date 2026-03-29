import pytest
from adf.copy_activity_manager import (
    CopyActivityType, SourceConnector, SinkConnector, CompressionType,
    CopyActivityConfig, CopyActivityRun, AdfCopyOrchestrator
)
from powerbi.premium_workspace import (
    WorkspaceMode, DeploymentStage, CapacityStatus, RefreshPolicy,
    WorkspaceCapacity, DeploymentPipeline, PremiumWorkspaceManager
)


@pytest.fixture
def bulk_insert_config():
    return CopyActivityConfig(
        activity_id="ACT001",
        activity_name="SQL_to_ADLS",
        activity_type=CopyActivityType.BULK_INSERT,
        source=SourceConnector.AZURE_SQL,
        sink=SinkConnector.ADLS,
        compression=CompressionType.GZIP
    )


@pytest.fixture
def incremental_config():
    return CopyActivityConfig(
        activity_id="ACT002",
        activity_name="Incremental_Orders",
        activity_type=CopyActivityType.INCREMENTAL_COPY,
        source=SourceConnector.AZURE_SQL,
        sink=SinkConnector.SYNAPSE,
        compression=CompressionType.NONE
    )


@pytest.fixture
def successful_run():
    run = CopyActivityRun("RUN001", "SQL_to_ADLS", 10000, 10000, 2_000_000_000, 120.0)
    run.mark_success()
    return run


@pytest.fixture
def failed_run():
    return CopyActivityRun("RUN002", "Failed_Copy", 5000, 0, 0, 10.0)


@pytest.fixture
def small_run():
    run = CopyActivityRun("RUN003", "Small_Copy", 1000, 900, 500_000, 30.0)
    run.mark_success()
    return run


@pytest.fixture
def sample_orchestrator():
    return AdfCopyOrchestrator("ORCH001")


@pytest.fixture
def premium_capacity():
    return WorkspaceCapacity("CAP001", "P2", CapacityStatus.ACTIVE, WorkspaceMode.PREMIUM)


@pytest.fixture
def fabric_capacity():
    return WorkspaceCapacity("CAP002", "F64", CapacityStatus.ACTIVE, WorkspaceMode.FABRIC)


@pytest.fixture
def suspended_capacity():
    return WorkspaceCapacity("CAP003", "P1", CapacityStatus.SUSPENDED, WorkspaceMode.PREMIUM)


@pytest.fixture
def complete_pipeline():
    p = DeploymentPipeline("PIP001", "Sales BI Pipeline", True)
    p._add_stage("S1", DeploymentStage.DEVELOPMENT)
    p._add_stage("S2", DeploymentStage.TEST)
    p._add_stage("S3", DeploymentStage.PRODUCTION)
    return p


@pytest.fixture
def incomplete_pipeline():
    p = DeploymentPipeline("PIP002", "Draft Pipeline", False)
    p._add_stage("S1", DeploymentStage.DEVELOPMENT)
    return p


@pytest.fixture
def sample_manager():
    return PremiumWorkspaceManager("MGR001")
