"""HTML 时间线可视化模块。

生成甘特图样式的血袋流转时间线 HTML 页面。
"""
from typing import Dict, List, Any


class TimelineRenderer:
    """时间线渲染器。"""

    def render_bag_timeline(self, bag_id: str, journey: List[Dict[str, Any]], anomalies: List[Dict[str, Any]] = None) -> str:
        """生成单个血袋的 HTML 时间线。

        Args:
            bag_id: 血袋编号
            journey: 轨迹节点列表
            anomalies: 异常列表

        Returns:
            HTML 字符串
        """
        anomalies = anomalies or []

        html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>血袋轨迹 - {bag_id}</title>
<style>
body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
h1 {{ color: #333; }}
.timeline {{ position: relative; margin: 20px 0; padding-left: 30px; }}
.timeline::before {{ content: ''; position: absolute; left: 10px; top: 0; bottom: 0; width: 2px; background: #007bff; }}
.node {{ position: relative; margin: 15px 0; padding: 10px 15px; background: white; border-radius: 5px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }}
.node::before {{ content: ''; position: absolute; left: -24px; top: 15px; width: 12px; height: 12px; border-radius: 50%; background: #007bff; }}
.node.anomaly {{ border-left: 4px solid #dc3545; }}
.node.anomaly::before {{ background: #dc3545; }}
.node-type {{ font-weight: bold; color: #007bff; margin-bottom: 5px; }}
.node-id {{ color: #666; font-size: 0.9em; }}
.node-time {{ color: #888; font-size: 0.85em; margin-top: 5px; }}
.node-data {{ margin-top: 8px; font-size: 0.9em; color: #333; }}
.summary {{ background: white; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
.summary-item {{ margin: 5px 0; }}
.anomaly-badge {{ background: #dc3545; color: white; padding: 2px 8px; border-radius: 3px; font-size: 0.8em; }}
</style>
</head>
<body>
<h1>🩸 血袋轨迹: {bag_id}</h1>

<div class="summary">
<div class="summary-item"><strong>节点数:</strong> {len(journey)}</div>
<div class="summary-item"><strong>异常数:</strong> {len(anomalies)}</div>
</div>

<h2>轨迹时间线</h2>
<div class="timeline">
"""

        anomaly_ids = set()
        for a in anomalies:
            if hasattr(a, 'node_id'):
                anomaly_ids.add(a.node_id)
            elif isinstance(a, dict):
                anomaly_ids.add(a.get("node_id", ""))

        for item in journey:
            node = item["node"]
            # 支持 TraceNode 对象和 dict 两种格式
            if hasattr(node, 'data'):
                node_id = node.node_id
                node_type = node.node_type
                node_data = node.data
            else:
                node_id = node.get("node_id", "")
                node_type = node.get("node_type", "")
                node_data = node.get("data", {})
            is_anomaly = node_id in anomaly_ids or node_type in anomaly_ids
            node_class = "anomaly" if is_anomaly else ""

            # 获取时间
            time_val = node_data.get("collected_at") or node_data.get("start_time") or node.metadata.get("created_at", "") if hasattr(node, 'metadata') else ""

            # 格式化节点类型
            type_labels = {
                "blood_bag": "🩸 血袋",
                "donor": "🅰️ 献血者",
                "patient": "🏥 患者",
                "transfusion_event": "💉 输血事件",
                "storage_unit": "📦 储存单元",
            }
            type_label = type_labels.get(node_type, node_type)

            # 获取关键数据
            key_data = []
            if node_type == "blood_bag":
                key_data.append(f"血型: {node_data.get('abo', '')}{node_data.get('rh', '')}")
            elif node_type == "transfusion_event":
                key_data.append(f"滴速: {node_data.get('flow_rate', 'N/A')}")

            html += f"""
<div class="node {node_class}">
<div class="node-type">{type_label}</div>
<div class="node-id">ID: {node_id}</div>
<div class="node-time">时间: {time_val}</div>
<div class="node-data">{" | ".join(key_data)}</div>
</div>
"""

        html += """
</div>
</body>
</html>"""
        return html

    def render_to_file(self, bag_id: str, journey: List[Dict[str, Any]], output_path: str, anomalies: List[Dict[str, Any]] = None) -> None:
        """渲染到文件。

        Args:
            bag_id: 血袋编号
            journey: 轨迹节点列表
            output_path: 输出文件路径
            anomalies: 异常列表
        """
        html = self.render_bag_timeline(bag_id, journey, anomalies)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)