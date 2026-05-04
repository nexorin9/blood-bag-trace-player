"""Node data structure for in-memory graph database."""
from dataclasses import dataclass, field
from typing import Any, Dict, Optional


@dataclass
class Node:
    """图数据库节点。

    Attributes:
        id: 节点唯一标识
        type: 节点类型（如 blood_bag, donor, patient, transfusion_event, storage_unit）
        data: 节点业务数据
        metadata: 节点元数据（如创建时间、版本等）
    """

    id: str
    type: str
    data: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __repr__(self) -> str:
        return f"Node(id={self.id}, type={self.type})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Node):
            return False
        return self.id == other.id and self.type == other.type

    def __hash__(self) -> int:
        return hash((self.id, self.type))

    def get(self, key: str, default: Any = None) -> Any:
        """获取节点数据中的字段。

        Args:
            key: 字段名
            default: 默认值

        Returns:
            字段值或默认值
        """
        return self.data.get(key, default)

    def to_dict(self) -> Dict[str, Any]:
        """将节点转换为字典。

        Returns:
            节点字典
        """
        return {
            "id": self.id,
            "type": self.type,
            "data": self.data,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Node":
        """从字典创建节点。

        Args:
            d: 节点字典

        Returns:
            Node 实例
        """
        return cls(
            id=d["id"],
            type=d["type"],
            data=d.get("data", {}),
            metadata=d.get("metadata", {}),
        )
