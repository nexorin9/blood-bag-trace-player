"""HTML 异常看板可视化模块。

生成异常汇总 HTML 页面，展示统计和明细。
"""
from typing import Dict, List, Any


class AnomalyDashboardRenderer:
    """异常看板渲染器。"""

    def render_anomaly_summary(self, anomalies: List[Dict[str, Any]]) -> str:
        """生成异常统计 HTML。

        Args:
            anomalies: 异常列表

        Returns:
            HTML 字符串
        """
        # 统计
        by_rule: Dict[str, int] = {}
        by_severity: Dict[str, int] = {}

        for a in anomalies:
            rule = a.get("rule", "unknown")
            severity = a.get("severity", "unknown")
            by_rule[rule] = by_rule.get(rule, 0) + 1
            by_severity[severity] = by_severity.get(severity, 0) + 1

        # 生成柱状图数据
        rule_names = list(by_rule.keys())
        rule_counts = list(by_rule.values())
        severity_names = list(by_severity.keys())
        severity_counts = list(by_severity.values())

        import json
        rule_data_json = json.dumps(list(zip(rule_names, rule_counts)))
        severity_data_json = json.dumps(list(zip(severity_names, severity_counts)))

        html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>异常看板</title>
<style>
body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
h1 {{ color: #333; }}
.summary {{ display: flex; gap: 20px; margin: 20px 0; }}
.card {{ background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); flex: 1; }}
.card h3 {{ margin-top: 0; color: #666; font-size: 0.9em; }}
.card .value {{ font-size: 2em; font-weight: bold; color: #333; }}
.card.critical .value {{ color: #dc3545; }}
.card.high .value {{ color: #fd7e14; }}
.card.medium .value {{ color: #ffc107; }}
.chart {{ background: white; padding: 20px; border-radius: 8px; margin: 20px 0; }}
table {{ width: 100%; border-collapse: collapse; }}
th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }}
th {{ background: #f8f9fa; }}
.badge {{ padding: 3px 8px; border-radius: 3px; font-size: 0.85em; }}
.badge.critical {{ background: #dc3545; color: white; }}
.badge.high {{ background: #fd7e14; color: white; }}
.badge.medium {{ background: #ffc107; color: #333; }}
</style>
</head>
<body>
<h1>🚨 异常看板</h1>

<div class="summary">
<div class="card">
<h3>异常总数</h3>
<div class="value">{len(anomalies)}</div>
</div>
<div class="card critical">
<h3>严重</h3>
<div class="value">{by_severity.get('critical', 0)}</div>
</div>
<div class="card high">
<h3>高危</h3>
<div class="value">{by_severity.get('high', 0)}</div>
</div>
<div class="card medium">
<h3>中等</h3>
<div class="value">{by_severity.get('medium', 0)}</div>
</div>
</div>

<div class="chart">
<h2>按规则类型统计</h2>
<div id="rule-chart" style="height: 200px; display: flex; align-items: flex-end; gap: 10px;"></div>
</div>

<div class="chart">
<h2>按严重程度统计</h2>
<div id="severity-chart" style="height: 200px; display: flex; align-items: flex-end; gap: 10px;"></div>
</div>

<h2>异常明细</h2>
<table>
<thead>
<tr><th>严重程度</th><th>规则</th><th>节点</th><th>说明</th></tr>
</thead>
<tbody>
"""

        for a in anomalies:
            severity = a.get("severity", "")
            rule = a.get("rule", "")
            node_id = a.get("node_id", "")
            message = a.get("message", "")

            html += f"""<tr>
<td><span class="badge {severity}">{severity}</span></td>
<td>{rule}</td>
<td>{node_id}</td>
<td>{message}</td>
</tr>
"""

        html += """
</tbody>
</table>
</body>
</html>"""
        return html

    def render_to_file(self, anomalies: List[Dict[str, Any]], output_path: str) -> None:
        """渲染到文件。

        Args:
            anomalies: 异常列表
            output_path: 输出文件路径
        """
        html = self.render_anomaly_summary(anomalies)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)