"""Graph builder for constructing graph database from dataset."""
from typing import Dict, Any, List, Optional

from .node import Node
from .edge import Edge
from .graph import Graph


class GraphBuilder:
    """从模拟数据构建图数据库的构建器。

    将血袋、献血者、患者、输血事件等数据映射为图节点和边。
    """

    def __init__(self):
        """初始化图构建器。"""
        self.graph = Graph()

    def build_from_dataset(self, dataset: Dict[str, Any]) -> Graph:
        """从完整数据集构建图。

        Args:
            dataset: DatasetBuilder.to_dict() 输出的数据集

        Returns:
            构建好的 Graph 对象
        """
        # 添加献血者节点
        for donor in dataset.get("donors", []):
            self.add_donor_node(donor)

        # 添加血袋节点 (DatasetBuilder.to_dict() 使用 "bags")
        for bag in dataset.get("bags", []):
            self.add_blood_bag_node(bag)

        # 添加患者节点
        for patient in dataset.get("patients", []):
            self.add_patient_node(patient)

        # 添加输血事件节点
        for event in dataset.get("transfusion_events", []):
            self.add_transfusion_event_node(event)

        # 添加储存单元节点
        for storage in dataset.get("storage_units", []):
            self.add_storage_unit_node(storage)

        # 添加关系边
        self.add_associations(dataset)

        return self.graph

    def add_blood_bag_node(self, bag_data: Dict[str, Any]) -> Node:
        """添加血袋节点。

        Args:
            bag_data: 血袋数据字典

        Returns:
            创建的节点
        """
        node = Node(
            id=bag_data["bag_id"],
            type="blood_bag",
            data=bag_data,
            metadata={"created_at": bag_data.get("collected_at")}
        )
        self.graph.add_node(node)
        return node

    def add_donor_node(self, donor_data: Dict[str, Any]) -> Node:
        """添加献血者节点。

        Args:
            donor_data: 献血者数据字典

        Returns:
            创建的节点
        """
        node = Node(
            id=donor_data["donor_id"],
            type="donor",
            data=donor_data,
            metadata={"created_at": donor_data.get("collected_at")}
        )
        self.graph.add_node(node)
        return node

    def add_patient_node(self, patient_data: Dict[str, Any]) -> Node:
        """添加患者节点。

        Args:
            patient_data: 患者数据字典

        Returns:
            创建的节点
        """
        node = Node(
            id=patient_data["patient_id"],
            type="patient",
            data=patient_data,
            metadata={}
        )
        self.graph.add_node(node)
        return node

    def add_transfusion_event_node(self, event_data: Dict[str, Any]) -> Node:
        """添加输血事件节点。

        Args:
            event_data: 输血事件数据字典

        Returns:
            创建的节点
        """
        node = Node(
            id=event_data["event_id"],
            type="transfusion_event",
            data=event_data,
            metadata={"start_time": event_data.get("start_time")}
        )
        self.graph.add_node(node)
        return node

    def add_storage_unit_node(self, storage_data: Dict[str, Any]) -> Node:
        """添加储存单元节点。

        Args:
            storage_data: 储存单元数据字典

        Returns:
            创建的节点
        """
        node = Node(
            id=storage_data["unit_id"],
            type="storage_unit",
            data=storage_data,
            metadata={}
        )
        self.graph.add_node(node)
        return node

    def add_associations(self, dataset: Dict[str, Any]) -> None:
        """创建各种关系的边。

        Args:
            dataset: 完整数据集
        """
        # 血袋 -> 献血者 (donated_by)
        for bag in dataset.get("bags", []):
            if bag.get("donor_id"):
                edge = Edge(
                    from_node=bag["bag_id"],
                    to_node=bag["donor_id"],
                    relation_type="donated_by",
                    weight=1.0,
                    metadata={}
                )
                try:
                    self.graph.add_edge(edge)
                except ValueError:
                    pass  # 节点可能不存在，跳过

        # 血袋 -> 储存单元 (stored_in)
        for bag in dataset.get("bags", []):
            if bag.get("storage_unit"):
                edge = Edge(
                    from_node=bag["bag_id"],
                    to_node=bag["storage_unit"],
                    relation_type="stored_in",
                    weight=1.0,
                    metadata={}
                )
                try:
                    self.graph.add_edge(edge)
                except ValueError:
                    pass

        # 患者 -> 输血事件 (received)
        for event in dataset.get("transfusion_events", []):
            if event.get("patient_id"):
                edge = Edge(
                    from_node=event["patient_id"],
                    to_node=event["event_id"],
                    relation_type="received",
                    weight=1.0,
                    metadata={"start_time": event.get("start_time")}
                )
                try:
                    self.graph.add_edge(edge)
                except ValueError:
                    pass

        # 血袋 -> 输血事件 (used_in)
        for event in dataset.get("transfusion_events", []):
            if event.get("bag_id"):
                edge = Edge(
                    from_node=event["bag_id"],
                    to_node=event["event_id"],
                    relation_type="used_in",
                    weight=1.0,
                    metadata={"start_time": event.get("start_time")}
                )
                try:
                    self.graph.add_edge(edge)
                except ValueError:
                    pass

        # 配血结果边 (matched_with) - DatasetBuilder uses "cross_matches"
        for cm in dataset.get("cross_matches", []):
            if cm.get("event_id") and cm.get("bag_id"):
                edge = Edge(
                    from_node=cm["event_id"],
                    to_node=cm["bag_id"],
                    relation_type="matched_with",
                    weight=1.0,
                    metadata={
                        "result": cm.get("result"),
                        "match_time": cm.get("cross_match_at")
                    }
                )
                try:
                    self.graph.add_edge(edge)
                except ValueError:
                    pass

        # 血袋 -> 温度日志 (has_temperature_log) - DatasetBuilder uses "storage_logs"
        for log in dataset.get("storage_logs", []):
            if log.get("bag_id") and log.get("unit_id"):
                edge = Edge(
                    from_node=log["bag_id"],
                    to_node=log["unit_id"],
                    relation_type="has_temperature_log",
                    weight=1.0,
                    metadata={
                        "temperature": log.get("temperature"),
                        "recorded_at": log.get("timestamp")
                    }
                )
                try:
                    self.graph.add_edge(edge)
                except ValueError:
                    pass

    def get_graph(self) -> Graph:
        """获取构建好的图。

        Returns:
            Graph 对象
        """
        return self.graph