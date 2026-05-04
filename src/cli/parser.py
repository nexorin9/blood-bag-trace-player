"""CLI 参数解析器模块。

提供命令行参数解析能力。
"""
import argparse
from typing import List, Optional


def create_parser() -> argparse.ArgumentParser:
    """创建 CLI 参数解析器。

    Returns:
        配置好的 ArgumentParser 实例
    """
    parser = argparse.ArgumentParser(
        prog="blood-bag-trace-player",
        description="血袋历史轨迹回放查询系统",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    # 全局参数
    parser.add_argument(
        "--bag-id",
        type=str,
        help="血袋编号（如 BAG-001）"
    )
    parser.add_argument(
        "--patient-id",
        type=str,
        help="患者编号"
    )
    parser.add_argument(
        "--anomaly-only",
        action="store_true",
        help="仅显示异常"
    )
    parser.add_argument(
        "--output-format",
        choices=["json", "table", "tree"],
        default="table",
        help="输出格式（默认 table）"
    )
    parser.add_argument(
        "--data-file",
        type=str,
        default="data/test.json",
        help="数据文件路径"
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="开启调试模式"
    )

    return parser


def create_subparsers(parser: argparse.ArgumentParser) -> argparse.ArgumentParser:
    """创建子命令解析器。

    Args:
        parser: 主解析器

    Returns:
        子命令解析器
    """
    subparsers = parser.add_subparsers(dest="command", help="子命令")

    # trace 子命令
    trace_parser = subparsers.add_parser(
        "trace",
        help="查询血袋完整轨迹"
    )
    trace_parser.add_argument("bag_id", type=str, help="血袋编号")
    trace_parser.add_argument(
        "--include-anomalies",
        action="store_true",
        help="包含异常信息"
    )

    # query-patient 子命令
    patient_parser = subparsers.add_parser(
        "query-patient",
        help="查询患者输血历史"
    )
    patient_parser.add_argument("patient_id", type=str, help="患者编号")

    # query-anomalies 子命令
    anomalies_parser = subparsers.add_parser(
        "query-anomalies",
        help="查询所有异常"
    )
    anomalies_parser.add_argument(
        "--severity",
        choices=["critical", "high", "medium", "low"],
        help="按严重程度筛选"
    )

    # generate-data 子命令
    generate_parser = subparsers.add_parser(
        "generate-data",
        help="生成模拟数据集"
    )
    generate_parser.add_argument(
        "--bags",
        type=int,
        default=10,
        help="血袋数量"
    )
    generate_parser.add_argument(
        "--patients",
        type=int,
        default=100,
        help="患者数量"
    )
    generate_parser.add_argument(
        "--output",
        type=str,
        default="data/generated.json",
        help="输出文件路径"
    )
    generate_parser.add_argument(
        "--seed",
        type=int,
        help="随机种子"
    )

    # interactive 子命令
    interactive_parser = subparsers.add_parser(
        "interactive",
        help="交互式查询模式"
    )

    # export-html 子命令
    export_parser = subparsers.add_parser(
        "export-html",
        help="导出 HTML 报告"
    )
    export_parser.add_argument(
        "--bag-id",
        type=str,
        help="血袋编号"
    )
    export_parser.add_argument(
        "--output",
        type=str,
        default="output",
        help="输出目录"
    )
    export_parser.add_argument(
        "--include-graph",
        action="store_true",
        help="包含关系图"
    )
    export_parser.add_argument(
        "--include-anomalies",
        action="store_true",
        help="包含异常看板"
    )

    return parser


def parse_args(args: Optional[List[str]] = None) -> argparse.Namespace:
    """解析命令行参数。

    Args:
        args: 命令行参数列表（默认 sys.argv）

    Returns:
        解析后的命名空间
    """
    parser = create_parser()
    create_subparsers(parser)
    return parser.parse_args(args)