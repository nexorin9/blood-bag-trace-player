"""查询接口层 — 数据类定义。

提供查询结果的结构化封装。
"""
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional


@dataclass
class QueryResult:
    """通用查询结果。"""
    success: bool
    message: str
    data: Any = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AnomalyResult:
    """异常查询结果。"""
    rule: str
    node_id: str
    severity: str
    message: str
    details: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "rule": self.rule,
            "node_id": self.node_id,
            "severity": self.severity,
            "message": self.message,
            "details": self.details
        }


@dataclass
class TraceNode:
    """轨迹节点。"""
    node_id: str
    node_type: str
    data: Dict[str, Any]
    relation: Optional[str] = None
    step: int = 0
    direction: str = "out"
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "node_id": self.node_id,
            "node_type": self.node_type,
            "data": self.data,
            "relation": self.relation,
            "step": self.step,
            "direction": self.direction,
            "metadata": self.metadata
        }


@dataclass
class BagTraceResult:
    """血袋轨迹查询结果。"""
    bag_id: str
    journey: List[TraceNode]
    anomalies: List[AnomalyResult]
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "bag_id": self.bag_id,
            "journey": [n.to_dict() for n in self.journey],
            "anomalies": [a.to_dict() for a in self.anomalies],
            "metadata": self.metadata
        }

    def get_node_count(self) -> int:
        return len(self.journey)

    def get_anomaly_count(self) -> int:
        return len(self.anomalies)

    def has_anomalies(self) -> bool:
        return len(self.anomalies) > 0


@dataclass
class PatientHistoryResult:
    """患者输血历史查询结果。"""
    patient_id: str
    transfusions: List[Dict[str, Any]]
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "patient_id": self.patient_id,
            "transfusions": self.transfusions,
            "metadata": self.metadata
        }

    def get_transfusion_count(self) -> int:
        return len(self.transfusions)