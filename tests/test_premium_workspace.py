import pytest
from powerbi.premium_workspace import (
    WorkspaceMode, DeploymentStage, CapacityStatus,
    WorkspaceCapacity, DeploymentPipeline, PremiumWorkspaceManager
)


class TestWorkspaceCapacity:
    def test_creation(self, premium_capacity):
        assert premium_capacity.capacity_id == "CAP001"
        assert premium_capacity.workspace_mode == WorkspaceMode.PREMIUM

    def test_is_premium(self, premium_capacity):
        assert premium_capacity.is_premium is True

    def test_is_premium_per_user(self):
        c = WorkspaceCapacity("C1", "PPU", CapacityStatus.ACTIVE, WorkspaceMode.PREMIUM_PER_USER)
        assert c.is_premium is True

    def test_is_not_premium(self, fabric_capacity):
        assert fabric_capacity.is_premium is False

    def test_is_fabric(self, fabric_capacity):
        assert fabric_capacity.is_fabric is True

    def test_is_not_fabric(self, premium_capacity):
        assert premium_capacity.is_fabric is False

    def test_is_active(self, premium_capacity):
        assert premium_capacity.is_active is True

    def test_is_not_active(self, suspended_capacity):
        assert suspended_capacity.is_active is False

    def test_is_suspended(self, suspended_capacity):
        assert suspended_capacity.is_suspended is True

    def test_is_not_suspended(self, premium_capacity):
        assert premium_capacity.is_suspended is False


class TestDeploymentPipeline:
    def test_creation(self, complete_pipeline):
        assert complete_pipeline.pipeline_id == "PIP001"
        assert complete_pipeline.is_production_ready is True

    def test_has_dev_stage(self, complete_pipeline):
        assert complete_pipeline.has_dev_stage is True

    def test_has_test_stage(self, complete_pipeline):
        assert complete_pipeline.has_test_stage is True

    def test_has_prod_stage(self, complete_pipeline):
        assert complete_pipeline.has_prod_stage is True

    def test_is_complete(self, complete_pipeline):
        assert complete_pipeline.is_complete is True

    def test_is_not_complete(self, incomplete_pipeline):
        assert incomplete_pipeline.is_complete is False

    def test_incomplete_missing_test_and_prod(self, incomplete_pipeline):
        assert incomplete_pipeline.has_dev_stage is True
        assert incomplete_pipeline.has_test_stage is False
        assert incomplete_pipeline.has_prod_stage is False


class TestPremiumWorkspaceManager:
    def test_creation(self, sample_manager):
        assert sample_manager.manager_id == "MGR001"

    def test_register_capacity(self, sample_manager, premium_capacity):
        sample_manager.register_capacity(premium_capacity)
        assert sample_manager.get_capacity("CAP001") == premium_capacity

    def test_register_duplicate_capacity_raises(self, sample_manager, premium_capacity):
        sample_manager.register_capacity(premium_capacity)
        with pytest.raises(ValueError):
            sample_manager.register_capacity(premium_capacity)

    def test_add_pipeline(self, sample_manager, complete_pipeline):
        sample_manager.add_pipeline(complete_pipeline)
        assert len(sample_manager.production_ready_pipelines) == 1

    def test_add_duplicate_pipeline_raises(self, sample_manager, complete_pipeline):
        sample_manager.add_pipeline(complete_pipeline)
        with pytest.raises(ValueError):
            sample_manager.add_pipeline(complete_pipeline)

    def test_active_capacities(self, sample_manager, premium_capacity, suspended_capacity):
        sample_manager.register_capacity(premium_capacity)
        sample_manager.register_capacity(suspended_capacity)
        assert len(sample_manager.active_capacities) == 1

    def test_suspended_capacities(self, sample_manager, premium_capacity, suspended_capacity):
        sample_manager.register_capacity(premium_capacity)
        sample_manager.register_capacity(suspended_capacity)
        assert len(sample_manager.suspended_capacities) == 1

    def test_production_ready_pipelines(self, sample_manager, complete_pipeline, incomplete_pipeline):
        sample_manager.add_pipeline(complete_pipeline)
        sample_manager.add_pipeline(incomplete_pipeline)
        assert len(sample_manager.production_ready_pipelines) == 1

    def test_summary(self, sample_manager, premium_capacity, complete_pipeline):
        sample_manager.register_capacity(premium_capacity)
        sample_manager.add_pipeline(complete_pipeline)
        summary = sample_manager.summary
        assert summary["manager_id"] == "MGR001"
        assert summary["total_capacities"] == 1
        assert summary["production_ready_pipelines"] == 1
