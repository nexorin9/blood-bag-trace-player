"""CLI export-html 子命令。

将查询结果导出为 HTML 报告文件。
"""
import json
import os
from typing import Optional

from graphdb.builder import GraphBuilder
from query.bag_tracer import BagTracer
from visualization.timeline import TimelineRenderer
from visualization.graph_view import GraphRenderer
from visualization.anomaly_dashboard import AnomalyDashboardRenderer


class ExportHtmlCommand:
    """HTML 导出命令类。"""

    def __init__(self, data_file: str = "data/test.json"):
        self.data_file = data_file
        self.tracer: Optional[BagTracer] = None
        self.timeline = TimelineRenderer()
        self.graph_view = GraphRenderer()
        self.anomaly_dashboard = AnomalyDashboardRenderer()

    def _load_tracer(self) -> BagTracer:
        """加载追踪器。"""
        if self.tracer is None:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            builder = GraphBuilder()
            graph = builder.build_from_dataset(data)
            self.tracer = BagTracer(graph)
        return self.tracer

    def execute(self, bag_id: str, output_dir: str = "output",
                include_graph: bool = False, include_anomalies: bool = False) -> None:
        """执行导出。

        Args:
            bag_id: 血袋编号
            output_dir: 输出目录
            include_graph: 是否包含关系图
            include_anomalies: 是否包含异常看板
        """
        tracer = self._load_tracer()

        # 创建输出目录
        os.makedirs(output_dir, exist_ok=True)

        # 导出时间线
        result = tracer.query_bag_full_trace(bag_id)
        journey_data = [{
            'node': n,
            'relation': n.relation,
            'step': n.step
        } for n in result.journey]

        timeline_path = os.path.join(output_dir, f"timeline_{bag_id}.html")
        self.timeline.render_to_file(bag_id, journey_data, timeline_path, result.anomalies)
        print(f"已导出时间线: {timeline_path}")

        # 导出关系图
        if include_graph:
            graph_path = os.path.join(output_dir, f"graph_{bag_id}.html")
            graph_data = self.tracer.graph.to_dict()
            self.graph_view.render_to_file(graph_data, graph_path)
            print(f"已导出关系图: {graph_path}")

        # 导出异常看板
        if include_anomalies:
            dashboard_path = os.path.join(output_dir, "anomalies.html")
            anomalies = tracer.query_all_anomalies()
            self.anomaly_dashboard.render_to_file(
                [a.to_dict() for a in anomalies],
                dashboard_path
            )
            print(f"已导出异常看板: {dashboard_path}")

        # 生成索引页
        self._generate_index(output_dir, bag_id, include_graph, include_anomalies)
        print(f"已生成索引页: {os.path.join(output_dir, 'index.html')}")

    def _generate_index(self, output_dir: str, bag_id: str,
                       include_graph: bool, include_anomalies: bool) -> None:
        """生成索引页。"""
        links = [
            f'<li><a href="timeline_{bag_id}.html">时间线 - {bag_id}</a></li>'
        ]

        if include_graph:
            links.append(f'<li><a href="graph_{bag_id}.html">关系图 - {bag_id}</a></li>')

        if include_anomalies:
            links.append(f'<li><a href="anomalies.html">异常看板</a></li>')

        html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>血袋轨迹报告 - {bag_id}</title>
<style>
body {{ font-family: Arial, sans-serif; margin: 40px; }}
h1 {{ color: #333; }}
ul {{ list-style-type: none; padding: 0; }}
li {{ margin: 10px 0; }}
a {{ color: #007bff; text-decoration: none; font-size: 1.1em; }}
a:hover {{ text-decoration: underline; }}
</style>
</head>
<body>
<h1>🩸 血袋轨迹报告</h1>
<p>血袋编号: <strong>{bag_id}</strong></p>
<h2>报告内容</h2>
<ul>
{chr(10).join(links)}
</ul>
</body>
</html>"""

        with open(os.path.join(output_dir, "index.html"), 'w', encoding='utf-8') as f:
            f.write(html)


def execute_export(bag_id: str, output_dir: str = "output",
                  include_graph: bool = False, include_anomalies: bool = False,
                  data_file: str = "data/test.json") -> None:
    """执行导出的便捷函数。"""
    cmd = ExportHtmlCommand(data_file)
    cmd.execute(bag_id, output_dir, include_graph, include_anomalies)