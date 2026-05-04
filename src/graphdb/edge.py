"""Edge data structure for in-memory graph database."""
from dataclasses import dataclass, field
from typing import Any, Dict, Optional


@dataclass
class Edge:
    """图数据库边（关系）。

    Attributes:
        from_node: 起始节点 ID
        to_node: 目标节点 ID
        relation_type: 关系类型（如 donated_by, transfused_to, stored_in, matched_with）
        weight: 边权重（可选，用于路径规划）
        metadata: 边元数据（如时间、状态等）
    """

    from_node: str
    to_node: str
    relation_type: str
    weight: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __repr__(self) -> str:
        return f"Edge({self.from_node} --[{self.relation_type}]--> {self.to_node})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Edge):
            return False
        return (
            self.from_node == other.from_node
            and self.to_node == other.to_node
            and self.relation_type == other.relation_type
        )

    def __hash__(self) -> int:
        return hash((self.from_node, self.to_node, self.relation_type))

    def to_dict(self) -> Dict[str, Any]:
        """将边转换为字典。

        Returns:
            边字典
        """
        return {
            "from_node": self.from_node,
            "to_node": self.to_node,
            "relation_type": self.relation_type,
            "weight": self.weight,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Edge":
        """从字典创建边。

        Args:
            d: 边字典

        Returns:
            Edge 实例
        """
        return cls(
            from_node=d["from_node"],
            to_node=d["to_node"],
            relation_type=d["relation_type"],
            weight=d.get("weight", 1.0),
            metadata=d.get("metadata", {}),
        )
