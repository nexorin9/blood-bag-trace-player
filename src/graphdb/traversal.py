"""图遍历引擎模块。

提供血袋轨迹查询、路径查找、环路检测等遍历能力。
"""
from typing import Dict, List, Optional, Any, Set, Tuple
from collections import deque

from .graph import Graph
from .node import Node
from .edge import Edge
from .query_base import QueryEngine, QueryResult


class TraversalEngine:
    """图遍历引擎。

    实现血袋轨迹查询、路径查找、环路检测等高级遍历功能。
    """

    def __init__(self, graph: Graph):
        """初始化遍历引擎。

        Args:
            graph: Graph 实例
        """
        self.graph = graph
        self.query_engine = QueryEngine(graph)

    def trace_bag_journey(self, bag_id: str) -> List[Dict[str, Any]]:
        """查询血袋的完整轨迹。

        从血袋节点出发，沿边遍历收集完整路径：
        献血者 ← 血袋 → 储存单元
               → 配血记录 → 患者 → 输血事件

        Args:
            bag_id: 血袋编号

        Returns:
            轨迹节点列表，每项包含节点信息和到达方式
        """
        bag_node = self.graph.get_node(bag_id)
        if not bag_node:
            return []

        journey = []
        visited = set()

        # 起始：血袋节点
        journey.append({
            "node": bag_node,
            "relation": None,
            "step": 0,
            "direction": "start"
        })
        visited.add(bag_id)

        # BFS 遍历
        queue = deque([(bag_id, 0)])
        while queue:
            current_id, depth = queue.popleft()
            if depth > 20:  # 防止无限循环
                continue

            edges = self.graph.get_adjacent_edges(current_id)
            for edge in edges:
                neighbor_id = edge.to_node if edge.from_node == current_id else edge.from_node
                if neighbor_id in visited:
                    continue

                neighbor = self.graph.get_node(neighbor_id)
                if not neighbor:
                    continue

                visited.add(neighbor_id)
                direction = "out" if edge.from_node == current_id else "in"
                journey.append({
                    "node": neighbor,
                    "relation": edge.relation_type,
                    "step": depth + 1,
                    "direction": direction,
                    "edge_metadata": edge.metadata
                })

                # 继续遍历
                if neighbor.type in ("blood_bag", "donor", "patient", "transfusion_event", "storage_unit"):
                    queue.append((neighbor_id, depth + 1))

        return journey

    def trace_donor_to_bags(self, donor_id: str) -> List[Node]:
        """从献血者查找其所有血袋。

        Args:
            donor_id: 献血者编号

        Returns:
            血袋节点列表
        """
        donor_node = self.graph.get_node(donor_id)
        if not donor_node:
            return []

        out_edges = self.graph.get_out_edges(donor_id)
        bag_ids = [e.to_node for e in out_edges if e.relation_type == "donated_by"]

        return [self.graph.nodes[bid] for bid in bag_ids if bid in self.graph.nodes]

    def trace_patient_transfusions(self, patient_id: str) -> List[Dict[str, Any]]:
        """从患者查找所有输血记录。

        Args:
            patient_id: 患者编号

        Returns:
            输血事件列表（含关联血袋信息）
        """
        patient_node = self.graph.get_node(patient_id)
        if not patient_node:
            return []

        # 获取所有出边（received 关系）
        out_edges = self.graph.get_out_edges(patient_id)
        event_ids = [e.to_node for e in out_edges if e.relation_type == "received"]

        transfusions = []
        for event_id in event_ids:
            event_node = self.graph.get_node(event_id)
            if not event_node:
                continue

            # 查找关联的血袋
            bag_node = None
            in_edges = self.graph.get_in_edges(event_id)
            for edge in in_edges:
                if edge.relation_type == "used_in":
                    bag_node = self.graph.get_node(edge.from_node)
                    break

            transfusions.append({
                "event": event_node,
                "bag": bag_node,
                "patient": patient_node
            })

        return transfusions

    def find_path_between(self, start_id: str, end_id: str, max_depth: int = 10) -> Optional[List[Dict[str, Any]]]:
        """查找两节点间的路径（BFS）。

        Args:
            start_id: 起始节点 ID
            end_id: 目标节点 ID
            max_depth: 最大深度

        Returns:
            路径列表（节点+边信息）或 None
        """
        if start_id == end_id:
            start_node = self.graph.get_node(start_id)
            if start_node:
                return [{"node": start_node, "relation": None}]
            return None

        visited = {start_id}
        queue = deque([(start_id, [{"node_id": start_id, "relation": None}])])

        while queue:
            current_id, path = queue.popleft()
            current_depth = len(path) - 1

            if current_depth >= max_depth:
                continue

            edges = self.graph.get_adjacent_edges(current_id)
            for edge in edges:
                neighbor_id = edge.to_node if edge.from_node == current_id else edge.from_node

                if neighbor_id == end_id:
                    return path + [{"node_id": neighbor_id, "relation": edge.relation_type, "edge": edge}]

                if neighbor_id not in visited:
                    visited.add(neighbor_id)
                    new_path = path + [{"node_id": neighbor_id, "relation": edge.relation_type, "edge": edge}]
                    queue.append((neighbor_id, new_path))

        return None

    def detect_cycle(self, start_id: Optional[str] = None) -> List[List[str]]:
        """检测图中环路（异常检测）。

        Args:
            start_id: 可选，从指定节点开始检测

        Returns:
            环路节点 ID 列表的列表
        """
        cycles = []
        visited = set()
        rec_stack = set()

        def dfs(node_id: str, path: List[str]) -> bool:
            visited.add(node_id)
            rec_stack.add(node_id)
            path.append(node_id)

            edges = self.graph.get_adjacent_edges(node_id)
            for edge in edges:
                neighbor_id = edge.to_node if edge.from_node == node_id else edge.from_node

                if neighbor_id not in visited:
                    if dfs(neighbor_id, path):
                        return True
                elif neighbor_id in rec_stack:
                    # 发现环路
                    cycle_start = path.index(neighbor_id)
                    cycle = path[cycle_start:]
                    if len(cycle) >= 3:  # 排除自环
                        cycles.append(cycle)

            path.pop()
            rec_stack.remove(node_id)
            return False

        if start_id:
            if start_id not in visited:
                dfs(start_id, [])
        else:
            for node_id in self.graph.nodes:
                if node_id not in visited:
                    dfs(node_id, [])

        return cycles

    def find_shortest_path(self, start_id: str, end_id: str) -> Optional[List[str]]:
        """使用 Dijkstra 思想找最短路径（边权重相同则为 BFS）。"""
        path = self.find_path_between(start_id, end_id)
        if path:
            return [p["node_id"] for p in path]
        return None

    def get_all_paths_from_bag(self, bag_id: str) -> Dict[str, List[Node]]:
        """获取从某血袋出发的所有可达节点，按关系类型分组。

        Args:
            bag_id: 血袋编号

        Returns:
            {关系类型: [节点列表]}
        """
        result: Dict[str, List[Node]] = {}
        visited = {bag_id}
        queue = deque([(bag_id, None)])

        while queue:
            current_id, incoming_relation = queue.popleft()

            edges = self.graph.get_adjacent_edges(current_id)
            for edge in edges:
                neighbor_id = edge.to_node if edge.from_node == current_id else edge.from_node

                if neighbor_id in visited:
                    continue

                visited.add(neighbor_id)
                neighbor = self.graph.get_node(neighbor_id)

                if neighbor:
                    rel = edge.relation_type
                    if rel not in result:
                        result[rel] = []
                    result[rel].append(neighbor)

                    # 继续遍历
                    queue.append((neighbor_id, rel))

        return result

    def timeline_sort(self, journey: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """将轨迹节点按时间排序。

        Args:
            journey: trace_bag_journey 返回的结果

        Returns:
            时间排序后的轨迹
        """
        def get_time(item: Dict[str, Any]) -> Optional[str]:
            node = item["node"]
            if "start_time" in node.metadata:
                return node.metadata["start_time"]
            if "time" in node.data:
                return node.data["time"]
            if "collected_at" in node.data:
                return node.data["collected_at"]
            if "created_at" in node.metadata:
                return node.metadata["created_at"]
            return item["step"]  # 使用步数作为fallback

        return sorted(journey, key=get_time)