"""血袋轨迹追踪器。

封装图数据库遍历和规则引擎，提供统一的查询接口。
"""
from typing import Dict, List, Any, Optional

from graphdb.graph import Graph
from graphdb.traversal import TraversalEngine
from rules.engine import RuleEngine
from query.interfaces import (
    BagTraceResult,
    TraceNode,
    AnomalyResult,
    PatientHistoryResult,
)


class BagTracer:
    """血袋轨迹追踪器。

    封装图数据库遍历和规则引擎，提供血袋轨迹查询和异常检测接口。
    """

    def __init__(self, graph: Graph):
        """初始化追踪器。

        Args:
            graph: Graph 实例
        """
        self.graph = graph
        self.traversal = TraversalEngine(graph)
        self.rule_engine = RuleEngine(graph)
        self.rule_engine.register_all_rules()

    def query_bag_full_trace(self, bag_id: str) -> BagTraceResult:
        """查询血袋完整轨迹。

        Args:
            bag_id: 血袋编号

        Returns:
            BagTraceResult 对象
        """
        journey_raw = self.traversal.trace_bag_journey(bag_id)

        # 转换为 TraceNode
        journey = []
        for item in journey_raw:
            node = item["node"]
            trace_node = TraceNode(
                node_id=node.id,
                node_type=node.type,
                data=node.data,
                relation=item.get("relation"),
                step=item.get("step", 0),
                direction=item.get("direction", "out"),
                metadata=item.get("edge_metadata", {})
            )
            journey.append(trace_node)

        # 查询异常
        anomalies = self.rule_engine.check_bag_id(bag_id)
        anomaly_results = [
            AnomalyResult(
                rule=a["rule"],
                node_id=a["node_id"],
                severity=a["severity"],
                message=a["message"],
                details=a.get("details", {})
            )
            for a in anomalies
        ]

        return BagTraceResult(
            bag_id=bag_id,
            journey=journey,
            anomalies=anomaly_results,
            metadata={"node_count": len(journey)}
        )

    def query_patient_history(self, patient_id: str) -> PatientHistoryResult:
        """查询患者输血历史。

        Args:
            patient_id: 患者编号

        Returns:
            PatientHistoryResult 对象
        """
        transfusions_raw = self.traversal.trace_patient_transfusions(patient_id)

        transfusions = []
        for item in transfusions_raw:
            event = item["event"]
            bag = item["bag"]

            transfusions.append({
                "event_id": event.id,
                "bag_id": bag.id if bag else None,
                "start_time": event.data.get("start_time"),
                "end_time": event.data.get("end_time"),
                "flow_rate": event.data.get("flow_rate"),
                "reaction_record": event.data.get("reaction_record"),
                "bag_data": bag.data if bag else None
            })

        return PatientHistoryResult(
            patient_id=patient_id,
            transfusions=transfusions,
            metadata={"count": len(transfusions)}
        )

    def query_anomalies_by_bag(self, bag_id: str) -> List[AnomalyResult]:
        """查询某血袋的所有异常。

        Args:
            bag_id: 血袋编号

        Returns:
            异常列表
        """
        anomalies = self.rule_engine.check_bag_id(bag_id)
        return [
            AnomalyResult(
                rule=a["rule"],
                node_id=a["node_id"],
                severity=a["severity"],
                message=a["message"],
                details=a.get("details", {})
            )
            for a in anomalies
        ]

    def query_all_anomalies(self) -> List[AnomalyResult]:
        """查询图中所有异常。

        Returns:
            所有异常的列表
        """
        anomalies = self.rule_engine.get_anomalies()
        return [
            AnomalyResult(
                rule=a["rule"],
                node_id=a["node_id"],
                severity=a["severity"],
                message=a["message"],
                details=a.get("details", {})
            )
            for a in anomalies
        ]

    def format_trace_as_dict(self, bag_id: str) -> Dict[str, Any]:
        """格式化血袋轨迹为字典。

        Args:
            bag_id: 血袋编号

        Returns:
            轨迹字典
        """
        result = self.query_bag_full_trace(bag_id)
        return result.to_dict()

    def format_patient_history_as_dict(self, patient_id: str) -> Dict[str, Any]:
        """格式化患者历史为字典。

        Args:
            patient_id: 患者编号

        Returns:
            历史字典
        """
        result = self.query_patient_history(patient_id)
        return result.to_dict()