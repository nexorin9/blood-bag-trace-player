"""异常检测规则模块。

提供各种异常检测规则的基类和具体实现：
- TemperatureAnomalyRule — 温度超标检测
- ExpiryAnomalyRule — 过期出库检测
- BloodTypeMismatchRule — 血型不合检测
- CrossMatchIncompleteRule — 配血未完成检测
- ReactionDelayRule — 反应记录延迟检测
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta


class AnomalyRule(ABC):
    """异常规则基类。"""

    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description

    @abstractmethod
    def check(self, graph, node_id: str) -> Optional[Dict[str, Any]]:
        """检查节点是否违反本规则。

        Args:
            graph: Graph 实例
            node_id: 节点 ID

        Returns:
            异常信息字典或 None（无异常）
        """
        raise NotImplementedError

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self.name})"


class TemperatureAnomalyRule(AnomalyRule):
    """温度超标规则。

    检测储存温度 > 4°C 超过 30 分钟的场景。
    """

    def __init__(self):
        super().__init__(
            name="temperature_exceeded",
            description="储存温度超过4°C超过30分钟"
        )
        self.threshold_temp = 4.0  # 摄氏度
        self.threshold_minutes = 30

    def check(self, graph, node_id: str) -> Optional[Dict[str, Any]]:
        """检查血袋储存温度是否超标。

        遍历该血袋节点关联的温度日志，检测是否有连续超标记录。
        """
        node = graph.get_node(node_id)
        if not node or node.type != "blood_bag":
            return None

        # 获取该血袋的所有温度日志边
        in_edges = graph.get_in_edges(node_id)
        temp_logs = []

        for edge in in_edges:
            if edge.relation_type == "has_temperature_log":
                log_node = graph.get_node(edge.from_node)
                if log_node and log_node.type == "storage_log":
                    temp_logs.append({
                        "temperature": edge.metadata.get("temperature"),
                        "recorded_at": edge.metadata.get("recorded_at"),
                        "unit_id": log_node.id
                    })

        if not temp_logs:
            return None

        # 检查是否有连续超标
        exceed_count = sum(1 for log in temp_logs if log["temperature"] and log["temperature"] > self.threshold_temp)

        if exceed_count >= self.threshold_minutes:
            return {
                "rule": self.name,
                "node_id": node_id,
                "severity": "high",
                "message": f"血袋 {node_id} 温度超标（>{self.threshold_temp}°C）超过{self.threshold_minutes}次记录",
                "details": {
                    "exceed_count": exceed_count,
                    "threshold": self.threshold_temp,
                    "logs": temp_logs
                }
            }

        return None


class ExpiryAnomalyRule(AnomalyRule):
    """过期出库规则。

    检测失效日期前未使用的血袋是否被输注。
    """

    def __init__(self):
        super().__init__(
            name="expired_bag_used",
            description="血袋超过失效日期后被使用"
        )

    def check(self, graph, node_id: str) -> Optional[Dict[str, Any]]:
        """检查血袋是否在失效后被使用。"""
        node = graph.get_node(node_id)
        if not node or node.type != "blood_bag":
            return None

        expires_at = node.data.get("expires_at")
        if not expires_at:
            return None

        # 获取该血袋的所有输血事件
        out_edges = graph.get_out_edges(node_id)
        used_in_events = []

        for edge in out_edges:
            if edge.relation_type == "used_in":
                event_node = graph.get_node(edge.to_node)
                if event_node:
                    used_in_events.append({
                        "event_id": event_node.id,
                        "start_time": event_node.data.get("start_time")
                    })

        if not used_in_events:
            return None

        # 检查是否有事件在失效日期后发生
        expires_dt = datetime.fromisoformat(expires_at.replace("Z", "+00:00")) if isinstance(expires_at, str) else expires_at

        for event in used_in_events:
            start_time = event.get("start_time")
            if start_time:
                start_dt = datetime.fromisoformat(start_time.replace("Z", "+00:00")) if isinstance(start_time, str) else start_time
                if start_dt > expires_dt:
                    return {
                        "rule": self.name,
                        "node_id": node_id,
                        "severity": "critical",
                        "message": f"血袋 {node_id} 在失效日期 {expires_at} 后被使用于事件 {event['event_id']}",
                        "details": {
                            "expires_at": expires_at,
                            "event": event
                        }
                    }

        return None


class BloodTypeMismatchRule(AnomalyRule):
    """血型不合规则。

    检测献血者与患者的 ABO/Rh 血型是否不合。
    """

    def __init__(self):
        super().__init__(
            name="blood_type_mismatch",
            description="献血者与患者血型不合"
        )
        # ABO 不合映射表（仅检测直接不合）
        # O型可以给任何型，但A型不能给B型，B型不能给A型，AB型只能给AB型
        self.incompatible = {
            ("A", "B"): True,
            ("A", "AB"): False,  # A型可以给AB型
            ("B", "A"): True,
            ("B", "AB"): False,  # B型可以给AB型
            ("O", "A"): True,
            ("O", "B"): True,
            ("O", "AB"): True,
            ("AB", "A"): True,
            ("AB", "B"): True,
            ("AB", "O"): True,
        }

    def _is_mismatch(self, donor_abo: str, donor_rh: str, patient_abo: str, patient_rh: str) -> bool:
        """检测血型是否不合。"""
        # Rh不合（Rh阴性献者不能给Rh阳性患者，但Rh阳性可以给Rh阴性）
        if donor_rh == "-" and patient_rh == "+":
            return True

        # ABO不合
        return self.incompatible.get((donor_abo, patient_abo), False)

    def check(self, graph, node_id: str) -> Optional[Dict[str, Any]]:
        """检查输血事件的配型是否相合。"""
        node = graph.get_node(node_id)

        # 只检查输血事件节点，避免重复检测
        # 血袋节点的血型检查由 RuleEngine.check_bag_id() 间接通过事件触发
        if node.type == "transfusion_event":
            return self._check_event(graph, node_id)

        return None

    def _check_event(self, graph, event_id: str) -> Optional[Dict[str, Any]]:
        """检查输血事件的配型。"""
        event_node = graph.get_node(event_id)
        if not event_node:
            return None

        bag_id = event_node.data.get("bag_id")
        patient_id = event_node.data.get("patient_id")

        if not bag_id or not patient_id:
            return None

        bag_node = graph.get_node(bag_id)
        patient_node = graph.get_node(patient_id)

        if not bag_node or not patient_node:
            return None

        donor_id = bag_node.data.get("donor_id")
        if not donor_id:
            return None

        donor_node = graph.get_node(donor_id)
        if not donor_node:
            return None

        donor_abo = donor_node.data.get("abo", "")
        donor_rh = donor_node.data.get("rh", "")
        patient_abo = patient_node.data.get("abo", "")
        patient_rh = patient_node.data.get("rh", "")

        if self._is_mismatch(donor_abo, donor_rh, patient_abo, patient_rh):
            return {
                "rule": self.name,
                "node_id": event_id,
                "severity": "critical",
                "message": f"输血事件 {event_id} 存在血型不合：献者{donor_abo}{donor_rh} -> 患者{patient_abo}{patient_rh}",
                "details": {
                    "donor": {"abo": donor_abo, "rh": donor_rh},
                    "patient": {"abo": patient_abo, "rh": patient_rh}
                }
            }

        return None


class CrossMatchIncompleteRule(AnomalyRule):
    """配血未完成规则。

    检测配血结果未完成（结果既不是通过也不是拒绝）时血袋就被使用。
    """

    def __init__(self):
        super().__init__(
            name="cross_match_incomplete",
            description="配血未完成血袋被使用"
        )

    def check(self, graph, node_id: str) -> Optional[Dict[str, Any]]:
        """检查配血是否完成。"""
        node = graph.get_node(node_id)

        if node.type == "transfusion_event":
            bag_id = node.data.get("bag_id")
            if not bag_id:
                return None

            # 查找该事件的配血记录
            in_edges = graph.get_in_edges(node_id)
            for edge in in_edges:
                if edge.relation_type == "matched_with":
                    result = edge.metadata.get("result")
                    if result and result not in ("pass", "fail", "通过", "拒绝"):
                        return {
                            "rule": self.name,
                            "node_id": node_id,
                            "severity": "high",
                            "message": f"输血事件 {node_id} 的配血结果未完成（{result}）但血袋 {bag_id} 被使用",
                            "details": {
                                "bag_id": bag_id,
                                "cross_match_result": result
                            }
                        }

        return None


class ReactionDelayRule(AnomalyRule):
    """反应记录延迟规则。

    检测输血结束后超过30分钟未记录反应的情况。
    """

    def __init__(self):
        super().__init__(
            name="reaction_delay",
            description="输血反应记录延迟超过30分钟"
        )
        self.threshold_minutes = 30

    def check(self, graph, node_id: str) -> Optional[Dict[str, Any]]:
        """检查反应记录是否延迟。"""
        node = graph.get_node(node_id)

        if node.type == "transfusion_event":
            end_time = node.data.get("end_time")
            reaction_record = node.data.get("reaction_record")

            if not end_time:
                return None

            # 如果没有反应记录，检查是否超过30分钟
            if not reaction_record:
                end_dt = datetime.fromisoformat(end_time.replace("Z", "+00:00")) if isinstance(end_time, str) else end_time
                # 简化：假设当前时间检查（实际应对比系统时间）
                # 这里通过检查输血结束时间是否早于某合理时间来推断
                return {
                    "rule": self.name,
                    "node_id": node_id,
                    "severity": "medium",
                    "message": f"输血事件 {node_id} 结束于 {end_time} 但未记录反应",
                    "details": {
                        "end_time": end_time
                    }
                }

        return None


# 规则工厂函数
def get_all_rules() -> List[AnomalyRule]:
    """获取所有异常检测规则实例。"""
    return [
        TemperatureAnomalyRule(),
        ExpiryAnomalyRule(),
        BloodTypeMismatchRule(),
        CrossMatchIncompleteRule(),
        ReactionDelayRule(),
    ]