import pytest
from adf.copy_activity_manager import (
    CopyActivityType, SourceConnector, SinkConnector, CompressionType,
    CopyActivityConfig, CopyActivityRun, AdfCopyOrchestrator
)


class TestCopyActivityConfig:
    def test_creation(self, bulk_insert_config):
        assert bulk_insert_config.activity_id == "ACT001"
        assert bulk_insert_config.activity_type == CopyActivityType.BULK_INSERT

    def test_is_bulk_insert(self, bulk_insert_config):
        assert bulk_insert_config.is_bulk_insert is True

    def test_is_not_bulk_insert(self, incremental_config):
        assert incremental_config.is_bulk_insert is False

    def test_is_incremental(self, incremental_config):
        assert incremental_config.is_incremental is True

    def test_is_staged(self):
        c = CopyActivityConfig("A1", "Staged", CopyActivityType.STAGED_COPY,
                               SourceConnector.ADLS, SinkConnector.SYNAPSE)
        assert c.is_staged is True

    def test_is_compressed(self, bulk_insert_config):
        assert bulk_insert_config.is_compressed is True

    def test_is_not_compressed(self, incremental_config):
        assert incremental_config.is_compressed is False

    def test_is_adls_sink(self, bulk_insert_config):
        assert bulk_insert_config.is_adls_sink is True

    def test_is_not_adls_sink(self, incremental_config):
        assert incremental_config.is_adls_sink is False

    def test_is_sql_source(self, bulk_insert_config):
        assert bulk_insert_config.is_sql_source is True

    def test_is_not_sql_source(self):
        c = CopyActivityConfig("A1", "Blob", CopyActivityType.BULK_INSERT,
                               SourceConnector.BLOB_STORAGE, SinkConnector.ADLS)
        assert c.is_sql_source is False


class TestCopyActivityRun:
    def test_creation(self, successful_run):
        assert successful_run.run_id == "RUN001"
        assert successful_run.is_success is True

    def test_throughput(self, successful_run):
        assert successful_run.throughput_rows_per_sec == pytest.approx(10000 / 120.0)

    def test_is_efficient(self, successful_run):
        assert successful_run.is_efficient is True

    def test_is_not_efficient(self, small_run):
        assert small_run.is_efficient is False

    def test_data_loss(self, small_run):
        assert small_run.data_loss == 100

    def test_no_data_loss(self, successful_run):
        assert successful_run.data_loss == 0

    def test_is_large_copy(self, successful_run):
        assert successful_run.is_large_copy is True

    def test_is_not_large_copy(self, small_run):
        assert small_run.is_large_copy is False

    def test_mark_success(self, failed_run):
        failed_run.mark_success()
        assert failed_run.is_success is True

    def test_mark_failed(self, successful_run):
        successful_run.mark_failed()
        assert successful_run.is_success is False

    def test_zero_duration_throughput(self):
        run = CopyActivityRun("R1", "test", 100, 100, 1000, 0)
        assert run.throughput_rows_per_sec == pytest.approx(100.0)


class TestAdfCopyOrchestrator:
    def test_creation(self, sample_orchestrator):
        assert sample_orchestrator.orchestrator_id == "ORCH001"

    def test_register_activity(self, sample_orchestrator, bulk_insert_config):
        sample_orchestrator.register_activity(bulk_insert_config)
        assert sample_orchestrator.get_activity("ACT001") == bulk_insert_config

    def test_register_duplicate_activity_raises(self, sample_orchestrator, bulk_insert_config):
        sample_orchestrator.register_activity(bulk_insert_config)
        with pytest.raises(ValueError):
            sample_orchestrator.register_activity(bulk_insert_config)

    def test_add_run(self, sample_orchestrator, successful_run):
        sample_orchestrator.add_run(successful_run)
        assert len(sample_orchestrator.successful_runs) == 1

    def test_add_duplicate_run_raises(self, sample_orchestrator, successful_run):
        sample_orchestrator.add_run(successful_run)
        with pytest.raises(ValueError):
            sample_orchestrator.add_run(successful_run)

    def test_successful_runs(self, sample_orchestrator, successful_run, failed_run):
        sample_orchestrator.add_run(successful_run)
        sample_orchestrator.add_run(failed_run)
        assert len(sample_orchestrator.successful_runs) == 1

    def test_failed_runs(self, sample_orchestrator, successful_run, failed_run):
        sample_orchestrator.add_run(successful_run)
        sample_orchestrator.add_run(failed_run)
        assert len(sample_orchestrator.failed_runs) == 1

    def test_total_bytes_copied(self, sample_orchestrator, successful_run, small_run):
        sample_orchestrator.add_run(successful_run)
        sample_orchestrator.add_run(small_run)
        assert sample_orchestrator.total_bytes_copied == 2_000_500_000

    def test_average_efficiency(self, sample_orchestrator, successful_run, small_run):
        sample_orchestrator.add_run(successful_run)
        sample_orchestrator.add_run(small_run)
        assert sample_orchestrator.average_efficiency == pytest.approx(0.5)

    def test_average_efficiency_empty(self, sample_orchestrator):
        assert sample_orchestrator.average_efficiency == 0.0

    def test_summary(self, sample_orchestrator, successful_run):
        sample_orchestrator.add_run(successful_run)
        summary = sample_orchestrator.summary
        assert summary["orchestrator_id"] == "ORCH001"
        assert summary["successful_runs"] == 1
