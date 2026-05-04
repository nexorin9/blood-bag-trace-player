"""HTML 图结构可视化模块。

生成血袋-献血者-患者关系网络图的 HTML 页面。
"""
from typing import Dict, List, Any


class GraphRenderer:
    """关系图渲染器。"""

    def render_relationship_graph(self, graph_data: Dict[str, Any]) -> str:
        """生成关系图 HTML。

        Args:
            graph_data: 图数据，包含 nodes 和 edges

        Returns:
            HTML 字符串
        """
        nodes = graph_data.get("nodes", {})
        edges = graph_data.get("edges", [])

        # 生成节点 JSON
        nodes_json = []
        for node_id, node in nodes.items():
            type_colors = {
                "blood_bag": "#dc3545",
                "donor": "#007bff",
                "patient": "#28a745",
                "transfusion_event": "#ffc107",
                "storage_unit": "#6c757d",
            }
            color = type_colors.get(node.get("type"), "#999")
            nodes_json.append({
                "id": node_id,
                "label": f"{node.get('type', '')[:10]}\n{node_id[:8]}",
                "color": color
            })

        edges_json = []
        for edge in edges:
            edges_json.append({
                "from": edge.get("from_node", ""),
                "to": edge.get("to_node", ""),
                "label": edge.get("relation_type", ""),
            })

        import json
        nodes_str = json.dumps(nodes_json)
        edges_str = json.dumps(edges_json)

        html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>关系网络图</title>
<style>
body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
h1 {{ color: #333; }}
#graph {{ width: 100%; height: 600px; border: 1px solid #ddd; background: white; }}
.legend {{ margin: 20px 0; padding: 10px; background: white; border-radius: 5px; }}
.legend-item {{ display: inline-block; margin-right: 20px; }}
.legend-color {{ display: inline-block; width: 16px; height: 16px; border-radius: 50%; margin-right: 5px; }}
</style>
</head>
<body>
<h1>🔗 关系网络图</h1>

<div class="legend">
<span class="legend-item"><span class="legend-color" style="background:#dc3545"></span>血袋</span>
<span class="legend-item"><span class="legend-color" style="background:#007bff"></span>献血者</span>
<span class="legend-item"><span class="legend-color" style="background:#28a745"></span>患者</span>
<span class="legend-item"><span class="legend-color" style="background:#ffc107"></span>输血事件</span>
<span class="legend-item"><span class="legend-color" style="background:#6c757d"></span>储存单元</span>
</div>

<svg id="graph"></svg>

<script src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
<script>
var nodes = new vis.DataSet({nodes_str});
var edges = new vis.DataSet({edges_str});

var container = document.getElementById('graph');
var data = {{ nodes: nodes, edges: edges }};
var options = {{
    nodes: {{
        shape: 'dot',
        size: 15,
        font: {{ size: 12 }}
    }},
    edges: {{
        arrows: 'to',
        font: {{ size: 10 }}
    }},
    physics: {{
        barnesHut: {{ gravitationalConstant: -2000 }}
    }}
}};
var network = new vis.Network(container, data, options);
</script>
</body>
</html>"""
        return html

    def render_to_file(self, graph_data: Dict[str, Any], output_path: str) -> None:
        """渲染到文件。

        Args:
            graph_data: 图数据
            output_path: 输出文件路径
        """
        html = self.render_relationship_graph(graph_data)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)