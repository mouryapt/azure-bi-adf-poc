from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


class CopyActivityType(Enum):
    BULK_INSERT = "BULK_INSERT"
    STAGED_COPY = "STAGED_COPY"
    PARALLEL_COPY = "PARALLEL_COPY"
    INCREMENTAL_COPY = "INCREMENTAL_COPY"


class SourceConnector(Enum):
    AZURE_SQL = "AZURE_SQL"
    BLOB_STORAGE = "BLOB_STORAGE"
    ADLS = "ADLS"
    COSMOS = "COSMOS"
    REST_API = "REST_API"


class SinkConnector(Enum):
    AZURE_SQL = "AZURE_SQL"
    ADLS = "ADLS"
    SYNAPSE = "SYNAPSE"
    BLOB = "BLOB"
    COSMOS = "COSMOS"


class CompressionType(Enum):
    NONE = "NONE"
    GZIP = "GZIP"
    SNAPPY = "SNAPPY"
    DEFLATE = "DEFLATE"


@dataclass
class CopyActivityConfig:
    activity_id: str
    activity_name: str
    activity_type: CopyActivityType
    source: SourceConnector
    sink: SinkConnector
    compression: CompressionType = CompressionType.NONE

    @property
    def is_bulk_insert(self) -> bool:
        return self.activity_type == CopyActivityType.BULK_INSERT

    @property
    def is_incremental(self) -> bool:
        return self.activity_type == CopyActivityType.INCREMENTAL_COPY

    @property
    def is_staged(self) -> bool:
        return self.activity_type == CopyActivityType.STAGED_COPY

    @property
    def is_compressed(self) -> bool:
        return self.compression != CompressionType.NONE

    @property
    def is_adls_sink(self) -> bool:
        return self.sink == SinkConnector.ADLS

    @property
    def is_sql_source(self) -> bool:
        return self.source == SourceConnector.AZURE_SQL


@dataclass
class CopyActivityRun:
    run_id: str
    activity_name: str
    rows_read: int
    rows_written: int
    bytes_copied: int
    duration_sec: float
    is_success: bool = False

    @property
    def throughput_rows_per_sec(self) -> float:
        return self.rows_written / max(1, self.duration_sec)

    @property
    def is_efficient(self) -> bool:
        if self.rows_read == 0:
            return False
        return (self.rows_written / self.rows_read) >= 0.95

    @property
    def data_loss(self) -> int:
        return self.rows_read - self.rows_written

    @property
    def is_large_copy(self) -> bool:
        return self.bytes_copied >= 1_073_741_824  # 1 GB

    def mark_success(self) -> None:
        self.is_success = True

    def mark_failed(self) -> None:
        self.is_success = False


@dataclass
class AdfCopyOrchestrator:
    orchestrator_id: str
    _activities: Dict[str, CopyActivityConfig] = field(default_factory=dict)
    _runs: Dict[str, CopyActivityRun] = field(default_factory=dict)

    def register_activity(self, activity: CopyActivityConfig) -> None:
        if activity.activity_id in self._activities:
            raise ValueError(f"Activity {activity.activity_id} already registered")
        self._activities[activity.activity_id] = activity

    def get_activity(self, activity_id: str) -> Optional[CopyActivityConfig]:
        return self._activities.get(activity_id)

    def add_run(self, run: CopyActivityRun) -> None:
        if run.run_id in self._runs:
            raise ValueError(f"Run {run.run_id} already exists")
        self._runs[run.run_id] = run

    @property
    def successful_runs(self) -> List[CopyActivityRun]:
        return [r for r in self._runs.values() if r.is_success]

    @property
    def failed_runs(self) -> List[CopyActivityRun]:
        return [r for r in self._runs.values() if not r.is_success]

    @property
    def total_bytes_copied(self) -> int:
        return sum(r.bytes_copied for r in self._runs.values())

    @property
    def average_efficiency(self) -> float:
        runs = list(self._runs.values())
        if not runs:
            return 0.0
        efficient = sum(1 for r in runs if r.is_efficient)
        return efficient / len(runs)

    @property
    def summary(self) -> dict:
        return {
            "orchestrator_id": self.orchestrator_id,
            "total_activities": len(self._activities),
            "total_runs": len(self._runs),
            "successful_runs": len(self.successful_runs),
            "failed_runs": len(self.failed_runs),
            "total_bytes_copied": self.total_bytes_copied,
            "average_efficiency": self.average_efficiency,
        }
