"""CLI 主入口模块。

组装所有子命令并提供 CLI 入口。
"""
import sys
import json
from typing import Any, Dict

from cli.parser import create_parser, create_subparsers, parse_args
from simulator.dataset_builder import DatasetBuilder
from graphdb.builder import GraphBuilder
from query.bag_tracer import BagTracer
from rules.engine import RuleEngine


def load_graph(data_file: str) -> Any:
    """加载数据并构建图。

    Args:
        data_file: 数据文件路径

    Returns:
        BagTracer 实例
    """
    with open(data_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    builder = GraphBuilder()
    graph = builder.build_from_dataset(data)
    return BagTracer(graph)


def cmd_trace(tracer: BagTracer, bag_id: str, include_anomalies: bool = False) -> None:
    """执行 trace 子命令。

    Args:
        tracer: BagTracer 实例
        bag_id: 血袋编号
        include_anomalies: 是否包含异常信息
    """
    result = tracer.query_bag_full_trace(bag_id)

    print(f"\n=== 血袋轨迹: {bag_id} ===")
    print(f"节点数: {result.get_node_count()}")
    print(f"异常数: {result.get_anomaly_count()}")

    print("\n--- 轨迹节点 ---")
    for node in result.journey:
        rel = node.relation or "(起始)"
        print(f"  [{node.step}] {node.node_type} ({node.node_id}) - {rel}")

    if include_anomalies and result.has_anomalies():
        print("\n--- 异常信息 ---")
        for a in result.anomalies:
            print(f"  [{a.severity}] {a.message}")


def cmd_query_patient(tracer: BagTracer, patient_id: str) -> None:
    """执行 query-patient 子命令。

    Args:
        tracer: BagTracer 实例
        patient_id: 患者编号
    """
    result = tracer.query_patient_history(patient_id)

    print(f"\n=== 患者输血历史: {patient_id} ===")
    print(f"输血次数: {result.get_transfusion_count()}")

    print("\n--- 输血记录 ---")
    for i, t in enumerate(result.transfusions, 1):
        print(f"  {i}. 血袋: {t['bag_id']}, 开始: {t['start_time']}, 反应: {t['reaction_record'] or '无'}")


def cmd_query_anomalies(tracer: BagTracer, severity: str = None) -> None:
    """执行 query-anomalies 子命令。

    Args:
        tracer: BagTracer 实例
        severity: 严重程度筛选
    """
    anomalies = tracer.query_all_anomalies()

    if severity:
        anomalies = [a for a in anomalies if a.severity == severity]

    print(f"\n=== 异常查询结果 ===")
    print(f"异常总数: {len(anomalies)}")

    if severity:
        print(f"（已按严重程度筛选: {severity}）")

    # 按类型分组
    by_rule: Dict[str, int] = {}
    by_severity: Dict[str, int] = {}

    for a in anomalies:
        by_rule[a.rule] = by_rule.get(a.rule, 0) + 1
        by_severity[a.severity] = by_severity.get(a.severity, 0) + 1

    print("\n--- 按规则类型 ---")
    for rule, count in by_rule.items():
        print(f"  {rule}: {count}")

    print("\n--- 按严重程度 ---")
    for sev, count in by_severity.items():
        print(f"  {sev}: {count}")

    print("\n--- 异常明细 ---")
    for a in anomalies[:20]:  # 限制显示前20条
        print(f"  [{a.severity}] {a.message}")


def cmd_generate_data(bags: int, patients: int, output: str, seed: int = None) -> None:
    """执行 generate-data 子命令。

    Args:
        bags: 血袋数量
        patients: 患者数量
        output: 输出文件路径
        seed: 随机种子
    """
    print(f"\n=== 生成数据集 ===")
    print(f"血袋数: {bags}, 患者数: {patients}")

    builder = DatasetBuilder(seed=seed)

    data = builder.generate(
        n_donors=bags * 2,
        n_bags=bags,
        n_patients=patients,
        n_events=bags,
        include_anomalies=True,
        anomaly_ratio=0.15,
    )

    builder.save_as_json(output)

    print(f"已保存到: {output}")


def cmd_interactive(tracer: BagTracer) -> None:
    """执行 interactive 子命令。

    Args:
        tracer: BagTracer 实例
    """
    print("\n=== 交互模式 ===")
    print("输入命令: trace <bag_id>, patient <patient_id>, anomalies, quit")

    while True:
        try:
            line = input("\n> ").strip()
            if not line:
                continue

            parts = line.split()
            cmd = parts[0].lower()

            if cmd == "quit" or cmd == "exit":
                print("退出")
                break
            elif cmd == "trace" and len(parts) >= 2:
                cmd_trace(tracer, parts[1])
            elif cmd == "patient" and len(parts) >= 2:
                cmd_query_patient(tracer, parts[1])
            elif cmd == "anomalies":
                cmd_query_anomalies(tracer)
            else:
                print("未知命令，有效命令: trace <bag_id>, patient <patient_id>, anomalies, quit")
        except EOFError:
            print("\n退出")
            break
        except KeyboardInterrupt:
            print("\n退出")
            break


def main() -> None:
    """CLI 主入口。"""
    args = parse_args()

    if not args.command:
        # 无子命令时显示帮助
        parser = create_parser()
        create_subparsers(parser)
        parser.print_help()
        return

    data_file = args.data_file

    try:
        if args.command == "trace":
            tracer = load_graph(data_file)
            cmd_trace(tracer, args.bag_id, args.include_anomalies)

        elif args.command == "query-patient":
            tracer = load_graph(data_file)
            cmd_query_patient(tracer, args.patient_id)

        elif args.command == "query-anomalies":
            tracer = load_graph(data_file)
            cmd_query_anomalies(tracer, args.severity)

        elif args.command == "generate-data":
            cmd_generate_data(args.bags, args.patients, args.output, args.seed)

        elif args.command == "interactive":
            tracer = load_graph(data_file)
            cmd_interactive(tracer)

        elif args.command == "export-html":
            print("export-html 命令暂未实现")

        else:
            print(f"未知命令: {args.command}")

    except Exception as e:
        print(f"错误: {e}")
        if args.debug:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()