"""In-memory graph database implementation."""
from typing import Dict, List, Optional, Any, Set
from collections import defaultdict

from .node import Node
from .edge import Edge


class Graph:
    """内存图数据库。

    使用 dict + list 实现，支持节点和边的增删查改。

    Attributes:
        nodes: 节点字典 {node_id: Node}
        edges: 边列表
    """

    def __init__(self):
        """初始化空图。"""
        self.nodes: Dict[str, Node] = {}
        self.edges: List[Edge] = []
        self._adjacency: Dict[str, List[Edge]] = defaultdict(list)
        self._reverse_adjacency: Dict[str, List[Edge]] = defaultdict(list)

    def add_node(self, node: Node) -> None:
        """添加节点。

        Args:
            node: 节点对象
        """
        self.nodes[node.id] = node

    def add_edge(self, edge: Edge) -> None:
        """添加边。

        Args:
            edge: 边对象

        Raises:
            ValueError: 如果起始或目标节点不存在
        """
        if edge.from_node not in self.nodes:
            raise ValueError(f"起始节点不存在: {edge.from_node}")
        if edge.to_node not in self.nodes:
            raise ValueError(f"目标节点不存在: {edge.to_node}")

        self.edges.append(edge)
        self._adjacency[edge.from_node].append(edge)
        self._reverse_adjacency[edge.to_node].append(edge)

    def get_node(self, node_id: str) -> Optional[Node]:
        """按 ID 获取节点。

        Args:
            node_id: 节点 ID

        Returns:
            节点对象或 None
        """
        return self.nodes.get(node_id)

    def get_edges(self) -> List[Edge]:
        """获取所有边。

        Returns:
            边列表
        """
        return self.edges

    def find_nodes_by_type(self, node_type: str) -> List[Node]:
        """按类型查找所有节点。

        Args:
            node_type: 节点类型

        Returns:
            匹配类型的所有节点
        """
        return [n for n in self.nodes.values() if n.type == node_type]

    def find_node_by_id(self, node_id: str) -> Optional[Node]:
        """按 ID 精确查找节点。

        Args:
            node_id: 节点 ID

        Returns:
            节点对象或 None
        """
        return self.nodes.get(node_id)

    def get_adjacent_edges(self, node_id: str) -> List[Edge]:
        """获取某节点的所有相邻边（出边+入边）。

        Args:
            node_id: 节点 ID

        Returns:
            相邻边列表
        """
        outgoing = self._adjacency.get(node_id, [])
        incoming = self._reverse_adjacency.get(node_id, [])
        return outgoing + incoming

    def get_out_edges(self, node_id: str) -> List[Edge]:
        """获取某节点的所有出边。

        Args:
            node_id: 节点 ID

        Returns:
            出边列表
        """
        return self._adjacency.get(node_id, [])

    def get_in_edges(self, node_id: str) -> List[Edge]:
        """获取某节点的所有入边。

        Args:
            node_id: 节点 ID

        Returns:
            入边列表
        """
        return self._reverse_adjacency.get(node_id, [])

    def degree(self, node_id: str) -> int:
        """计算节点度数（出边+入边）。

        Args:
            node_id: 节点 ID

        Returns:
            度数
        """
        out_count = len(self._adjacency.get(node_id, []))
        in_count = len(self._reverse_adjacency.get(node_id, []))
        return out_count + in_count

    def node_count(self) -> int:
        """获取节点总数。

        Returns:
            节点数量
        """
        return len(self.nodes)

    def edge_count(self) -> int:
        """获取边总数。

        Returns:
            边数量
        """
        return len(self.edges)

    def to_dict(self) -> Dict[str, Any]:
        """将图转换为字典。

        Returns:
            图字典
        """
        return {
            "nodes": {node_id: node.to_dict() for node_id, node in self.nodes.items()},
            "edges": [edge.to_dict() for edge in self.edges],
            "node_count": self.node_count(),
            "edge_count": self.edge_count(),
        }

    def __repr__(self) -> str:
        return f"Graph(nodes={self.node_count()}, edges={self.edge_count()})"
