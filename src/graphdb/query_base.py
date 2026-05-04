"""基础查询接口模块。

提供图数据库的高级查询能力。
"""
from typing import Dict, List, Optional, Any, Callable
from collections import defaultdict

from .graph import Graph
from .node import Node
from .edge import Edge


class QueryFilter:
    """查询过滤器基类。"""

    def matches(self, node: Node) -> bool:
        """判断节点是否匹配过滤条件。"""
        raise NotImplementedError


class NodeTypeFilter(QueryFilter):
    """按节点类型过滤。"""

    def __init__(self, node_type: str):
        self.node_type = node_type

    def matches(self, node: Node) -> bool:
        return node.type == self.node_type


class NodeAttributeFilter(QueryFilter):
    """按节点属性过滤。"""

    def __init__(self, key: str, value: Any):
        self.key = key
        self.value = value

    def matches(self, node: Node) -> bool:
        return node.data.get(self.key) == self.value


class QueryResult:
    """查询结果封装类。"""

    def __init__(self, nodes: List[Node] = None, edges: List[Edge] = None, metadata: Dict[str, Any] = None):
        self.nodes = nodes or []
        self.edges = edges or []
        self.metadata = metadata or {}

    def to_dict(self) -> Dict[str, Any]:
        return {
            "nodes": [n.to_dict() for n in self.nodes],
            "edges": [e.to_dict() for e in self.edges],
            "metadata": self.metadata,
        }

    def __repr__(self) -> str:
        return f"QueryResult(nodes={len(self.nodes)}, edges={len(self.edges)})"


class QueryEngine:
    """图数据库基础查询引擎。

    提供高级查询接口，包括：
    - 按类型批量查询节点
    - 按属性筛选
    - 邻接关系查询
    - 子图提取
    - 路径查询
    """

    def __init__(self, graph: Graph):
        """初始化查询引擎。

        Args:
            graph: Graph 实例
        """
        self.graph = graph

    def find_nodes(
        self,
        filters: Optional[List[QueryFilter]] = None,
        node_type: Optional[str] = None,
    ) -> List[Node]:
        """查询节点。

        Args:
            filters: 过滤器列表
            node_type: 节点类型（与 filters 二选一）

        Returns:
            匹配的节点列表
        """
        if node_type:
            nodes = self.graph.find_nodes_by_type(node_type)
        else:
            nodes = list(self.graph.nodes.values())

        if filters:
            nodes = [n for n in nodes if all(f.matches(n) for f in filters)]

        return nodes

    def find_node_by_id(self, node_id: str) -> Optional[Node]:
        """按 ID 精确查找节点。"""
        return self.graph.find_node_by_id(node_id)

    def get_neighbors(
        self,
        node_id: str,
        direction: Optional[str] = None,
        edge_relation: Optional[str] = None,
    ) -> List[Node]:
        """获取节点的所有相邻节点。

        Args:
            node_id: 节点 ID
            direction: 'in', 'out', 或 None（两者）
            edge_relation: 边关系类型过滤

        Returns:
            相邻节点列表
        """
        if direction == 'in':
            edges = self.graph.get_in_edges(node_id)
        elif direction == 'out':
            edges = self.graph.get_out_edges(node_id)
        else:
            edges = self.graph.get_adjacent_edges(node_id)

        if edge_relation:
            edges = [e for e in edges if e.relation_type == edge_relation]

        neighbor_ids = set()
        for edge in edges:
            if edge.from_node == node_id:
                neighbor_ids.add(edge.to_node)
            else:
                neighbor_ids.add(edge.from_node)

        return [self.graph.nodes[nid] for nid in neighbor_ids if nid in self.graph.nodes]

    def get_edges_between(self, node_id1: str, node_id2: str) -> List[Edge]:
        """获取两个节点之间的所有边。"""
        all_edges = self.graph.get_adjacent_edges(node_id1)
        return [
            e for e in all_edges
            if (e.from_node == node_id1 and e.to_node == node_id2) or
               (e.from_node == node_id2 and e.to_node == node_id1)
        ]

    def extract_subgraph(
        self,
        center_node_id: str,
        depth: int = 1,
        direction: Optional[str] = None,
    ) -> QueryResult:
        """提取以某节点为中心的子图。

        Args:
            center_node_id: 中心节点 ID
            depth: 遍历深度
            direction: 'in', 'out', 或 None（两者）

        Returns:
            子图结果
        """
        visited = set()
        edges_collected = []
        nodes_to_visit = [(center_node_id, 0)]
        visited.add(center_node_id)

        while nodes_to_visit:
            current_id, current_depth = nodes_to_visit.pop(0)
            if current_depth >= depth:
                continue

            if direction == 'in':
                edges = self.graph.get_in_edges(current_id)
            elif direction == 'out':
                edges = self.graph.get_out_edges(current_id)
            else:
                edges = self.graph.get_adjacent_edges(current_id)

            for edge in edges:
                edges_collected.append(edge)
                neighbor_id = edge.to_node if edge.from_node == current_id else edge.from_node
                if neighbor_id not in visited:
                    visited.add(neighbor_id)
                    nodes_to_visit.append((neighbor_id, current_depth + 1))

        nodes = [self.graph.nodes[nid] for nid in visited if nid in self.graph.nodes]

        return QueryResult(nodes=nodes, edges=edges_collected)

    def count_nodes_by_type(self) -> Dict[str, int]:
        """统计每种类型节点的数量。"""
        counts: Dict[str, int] = defaultdict(int)
        for node in self.graph.nodes.values():
            counts[node.type] += 1
        return dict(counts)

    def count_edges_by_relation(self) -> Dict[str, int]:
        """统计每种关系边的数量。"""
        counts: Dict[str, int] = defaultdict(int)
        for edge in self.graph.edges:
            counts[edge.relation_type] += 1
        return dict(counts)

    def get_node_stats(self, node_id: str) -> Dict[str, Any]:
        """获取节点统计信息。"""
        node = self.graph.nodes.get(node_id)
        if not node:
            return {}

        in_edges = self.graph.get_in_edges(node_id)
        out_edges = self.graph.get_out_edges(node_id)

        return {
            "node_id": node_id,
            "type": node.type,
            "in_degree": len(in_edges),
            "out_degree": len(out_edges),
            "total_degree": self.graph.degree(node_id),
            "in_relations": list(set(e.relation_type for e in in_edges)),
            "out_relations": list(set(e.relation_type for e in out_edges)),
        }

    def batch_query(self, node_ids: List[str]) -> Dict[str, Optional[Node]]:
        """批量查询节点。"""
        return {nid: self.graph.nodes.get(nid) for nid in node_ids}

    def search_by_attribute(self, key: str, value: Any) -> List[Node]:
        """按属性值搜索节点。"""
        return [
            node for node in self.graph.nodes.values()
            if node.data.get(key) == value
        ]

    def get_graph_summary(self) -> Dict[str, Any]:
        """获取图的整体摘要。"""
        return {
            "node_count": self.graph.node_count(),
            "edge_count": self.graph.edge_count(),
            "node_types": self.count_nodes_by_type(),
            "edge_relations": self.count_edges_by_relation(),
        }