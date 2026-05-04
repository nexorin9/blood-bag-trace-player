#!/usr/bin/env python3
"""命令行数据集生成工具。"""
import argparse
import sys
import os

# 添加父目录到路径以导入 src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from simulator.dataset_builder import DatasetBuilder


def main():
    parser = argparse.ArgumentParser(
        description='生成输血科模拟数据集',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python generate_dataset.py --bags 50 --patients 100 --output ./data/test.json
  python generate_dataset.py --bags 10 --output ./data/sample.json --seed 42
  python generate_dataset.py --bags 100 --patients 200 --events 150 --output ./data/large.json
        """
    )

    parser.add_argument(
        '--bags', '-n',
        type=int,
        default=50,
        help='血袋数量 (默认: 50)'
    )

    parser.add_argument(
        '--donors',
        type=int,
        default=20,
        help='献血者数量 (默认: 20)'
    )

    parser.add_argument(
        '--patients', '-p',
        type=int,
        default=100,
        help='患者数量 (默认: 100)'
    )

    parser.add_argument(
        '--events', '-e',
        type=int,
        default=80,
        help='输血事件数量 (默认: 80)'
    )

    parser.add_argument(
        '--output', '-o',
        type=str,
        required=True,
        help='输出 JSON 文件路径'
    )

    parser.add_argument(
        '--seed',
        type=int,
        default=None,
        help='随机种子 (默认: None，每次不同)'
    )

    parser.add_argument(
        '--no-anomalies',
        action='store_true',
        help='不生成异常数据'
    )

    parser.add_argument(
        '--csv',
        action='store_true',
        help='同时导出 CSV 格式'
    )

    args = parser.parse_args()

    # 确保输出目录存在
    output_dir = os.path.dirname(args.output)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    print(f"正在生成数据集...")
    print(f"  献血者: {args.donors}")
    print(f"  血袋: {args.bags}")
    print(f"  患者: {args.patients}")
    print(f"  输血事件: {args.events}")
    print(f"  异常数据: {'否' if args.no_anomalies else '是'}")
    print(f"  输出: {args.output}")
    if args.seed:
        print(f"  种子: {args.seed}")

    # 生成数据集
    builder = DatasetBuilder(seed=args.seed)
    data = builder.generate(
        n_donors=args.donors,
        n_bags=args.bags,
        n_patients=args.patients,
        n_events=args.events,
        include_anomalies=not args.no_anomalies,
    )

    # 保存 JSON
    builder.save_as_json(args.output)
    print(f"\nJSON 已保存: {args.output}")

    # 可选：保存 CSV
    if args.csv:
        csv_dir = os.path.join(output_dir, 'csv') if output_dir else './csv'
        builder.save_as_csv(csv_dir)
        print(f"CSV 已保存到: {csv_dir}/")

    # 打印统计摘要
    summary = builder.get_summary()
    print(f"\n数据集统计:")
    print(f"  献血者: {summary['donors']}")
    print(f"  血袋: {summary['bags']}")
    print(f"  患者: {summary['patients']}")
    print(f"  配血记录: {summary['cross_matches']}")
    print(f"  输血事件: {summary['transfusion_events']}")
    print(f"  储存单元: {summary['storage_units']}")
    print(f"  温度日志: {summary['storage_logs']}")

    print("\n完成!")


if __name__ == '__main__':
    main()