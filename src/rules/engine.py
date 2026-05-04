"""规则执行引擎模块。

对图中的节点和边批量执行异常规则，输出异常列表。
"""
from typing import Dict, List, Any, Optional
from collections import defaultdict

from graphdb.graph import Graph
from rules.anomaly_rules import AnomalyRule, get_all_rules


class RuleEngine:
    """异常规则执行引擎。

    注册并执行各种异常检测规则，支持批量检查和异常摘要统计。
    """

    def __init__(self, graph: Graph):
        """初始化规则引擎。

        Args:
            graph: Graph 实例
        """
        self.graph = graph
        self.rules: List[AnomalyRule] = []

    def register_rule(self, rule: AnomalyRule) -> None:
        """注册规则。

        Args:
            rule: 异常规则实例
        """
        self.rules.append(rule)

    def register_all_rules(self) -> None:
        """注册所有内置规则。"""
        self.rules.extend(get_all_rules())

    def check_node(self, node_id: str) -> List[Dict[str, Any]]:
        """对单个节点执行所有适用规则。

        Args:
            node_id: 节点 ID

        Returns:
            异常列表
        """
        anomalies = []
        for rule in self.rules:
            result = rule.check(self.graph, node_id)
            if result:
                anomalies.append(result)
        return anomalies

    def check_graph(self) -> List[Dict[str, Any]]:
        """批量检查整张图的所有节点。

        Returns:
            所有异常列表
        """
        all_anomalies = []
        for node_id in self.graph.nodes:
            node_anomalies = self.check_node(node_id)
            all_anomalies.extend(node_anomalies)
        return all_anomalies

    def check_bag_id(self, bag_id: str) -> List[Dict[str, Any]]:
        """按血袋编号执行检查。

        Args:
            bag_id: 血袋编号

        Returns:
            该血袋相关的异常列表
        """
        bag_node = self.graph.get_node(bag_id)
        if not bag_node:
            return []

        anomalies = self.check_node(bag_id)

        # 同时检查该血袋关联的输血事件
        out_edges = self.graph.get_out_edges(bag_id)
        for edge in out_edges:
            if edge.relation_type == "used_in":
                event_anomalies = self.check_node(edge.to_node)
                anomalies.extend(event_anomalies)

        return anomalies

    def get_anomalies(self) -> List[Dict[str, Any]]:
        """获取异常列表。

        Returns:
            所有检测到的异常
        """
        return self.check_graph()

    def get_anomaly_summary(self) -> Dict[str, Any]:
        """获取异常摘要统计。

        Returns:
            异常统计字典 {规则名: 数量}
        """
        anomalies = self.get_anomalies()
        summary: Dict[str, int] = defaultdict(int)

        for anomaly in anomalies:
            rule_name = anomaly.get("rule", "unknown")
            summary[rule_name] += 1

        return {
            "total": len(anomalies),
            "by_rule": dict(summary),
            "by_severity": self._summarize_by_severity(anomalies)
        }

    def _summarize_by_severity(self, anomalies: List[Dict[str, Any]]) -> Dict[str, int]:
        """按严重程度统计异常。

        Args:
            anomalies: 异常列表

        Returns:
            {严重程度: 数量}
        """
        result: Dict[str, int] = defaultdict(int)
        for anomaly in anomalies:
            severity = anomaly.get("severity", "unknown")
            result[severity] += 1
        return dict(result)

    def get_anomalies_by_type(self, rule_name: str) -> List[Dict[str, Any]]:
        """获取指定类型的异常。

        Args:
            rule_name: 规则名称

        Returns:
            该类型的异常列表
        """
        anomalies = self.get_anomalies()
        return [a for a in anomalies if a.get("rule") == rule_name]

    def get_anomalies_by_severity(self, severity: str) -> List[Dict[str, Any]]:
        """获取指定严重程度的异常。

        Args:
            severity: 严重程度（critical, high, medium, low）

        Returns:
            该程度的异常列表
        """
        anomalies = self.get_anomalies()
        return [a for a in anomalies if a.get("severity") == severity]

    def clear_anomalies(self) -> None:
        """清空所有异常（用于重新检查）。"""
        # 规则引擎无状态，每次check_graph都是重新计算
        pass