"""基础模拟器类 — 提供姓名、日期、ID生成工具。"""
import random
import hashlib
from datetime import datetime, timedelta
from typing import Optional


class BaseSimulator:
    """基础模拟器，提供通用生成方法。

    Attributes:
        seed: 随机种子，用于可重现性
    """

    # 常见姓氏（中国）
    SURNAMES = [
        "王", "李", "张", "刘", "陈", "杨", "赵", "黄", "周", "吴",
        "徐", "孙", "胡", "朱", "高", "林", "何", "郭", "马", "罗",
        "梁", "宋", "郑", "谢", "韩", "唐", "冯", "于", "董", "萧",
        "程", "曹", "袁", "邓", "许", "傅", "沈", "曾", "彭", "吕",
        "苏", "卢", "蒋", "蔡", "贾", "丁", "魏", "薛", "叶", "阎",
        "余", "潘", "杜", "戴", "夏", "钟", "汪", "田", "任", "姜",
        "范", "方", "石", "姚", "谭", "廖", "邹", "熊", "金", "陆",
        "郝", "孔", "白", "崔", "康", "谢", "毛", "邱", "秦", "江",
    ]

    # 常见名字
    GIVEN_NAMES = [
        "伟", "芳", "娜", "敏", "静", "丽", "强", "磊", "军", "洋",
        "勇", "艳", "杰", "涛", "明", "超", "秀英", "霞", "平", "刚",
        "桂英", "芬", "玲", "建华", "志明", "海", "娟", "志强", "燕",
        "华", "红", "玉兰", "玉珍", "淑英", "兰", "秀兰", "冬梅", "秀珍",
        "颖", "欣", "怡", "倩", "颖", "颖", "婷", "琪", "涵", "晨",
    ]

    def __init__(self, seed: Optional[int] = None):
        """初始化模拟器。

        Args:
            seed: 随机种子。默认 None（每次不同）。
        """
        if seed is not None:
            random.seed(seed)
        self.seed = seed

    def generate_name(self) -> str:
        """生成随机中文姓名。

        Returns:
            格式：姓氏+名字（1-2个字）
        """
        surname = random.choice(self.SURNAMES)
        given_name = random.choice(self.GIVEN_NAMES)
        # 30%概率双字名
        if random.random() < 0.3:
            given_name += random.choice(self.GIVEN_NAMES)
        return surname + given_name

    def generate_id(self, prefix: str = "ID", length: int = 8) -> str:
        """生成带前缀的唯一ID。

        Args:
            prefix: ID前缀（如 BAG, DONOR）
            length: 数字部分长度

        Returns:
            格式：PREFIX-XXXXXXXX（数字部分）
        """
        range_start = 10 ** (length - 1)
        range_end = 10 ** length - 1
        number = random.randint(range_start, range_end)
        return f"{prefix}-{number}"

    def generate_date(
        self,
        start_year: int = 2020,
        end_year: int = 2024,
        start_month: int = 1,
        end_month: int = 12,
    ) -> datetime:
        """生成随机日期。

        Args:
            start_year: 起始年份
            end_year: 结束年份
            start_month: 起始月份
            end_month: 结束月份

        Returns:
            随机日期时间
        """
        year = random.randint(start_year, end_year)
        month = random.randint(start_month, end_month)
        day = random.randint(1, 28)  # 统一用28天避免月份问题
        hour = random.randint(0, 23)
        minute = random.randint(0, 59)
        second = random.randint(0, 59)
        return datetime(year, month, day, hour, minute, second)

    def generate_past_date(
        self,
        days_ago: int = 30,
        max_days_ago: int = 365,
    ) -> datetime:
        """生成过去某个时间点的日期。

        Args:
            days_ago: 至少多少天前
            max_days_ago: 最多多少天前

        Returns:
            过去的日期时间
        """
        days = random.randint(days_ago, max_days_ago)
        return datetime.now() - timedelta(days=days)

    def generate_future_date(
        self,
        days_ahead: int = 1,
        max_days_ahead: int = 35,
    ) -> datetime:
        """生成未来某个时间点的日期。

        Args:
            days_ahead: 至少多少天后
            max_days_ahead: 最多多少天后

        Returns:
            未来的日期时间
        """
        days = random.randint(days_ahead, max_days_ahead)
        return datetime.now() + timedelta(days=days)

    def generate_blood_type_code(self, abo: str, rh: str) -> str:
        """生成血型代码。

        Args:
            abo: ABO血型（A/B/AB/O）
            rh: Rh血型（+/s）

        Returns:
            血型代码（如 A+, AB-）
        """
        rh_display = "+" if rh == "+" else "-"
        return f"{abo}{rh_display}"

    def generate_hash_id(self, text: str) -> str:
        """基于文本生成哈希ID（用于确定性ID）。

        Args:
            text: 输入文本

        Returns:
            哈希前8位
        """
        h = hashlib.md5(text.encode()).hexdigest()
        return h[:8].upper()


# 全局默认实例
_default_simulator: Optional[BaseSimulator] = None


def get_default_simulator() -> BaseSimulator:
    """获取全局默认模拟器实例。"""
    global _default_simulator
    if _default_simulator is None:
        _default_simulator = BaseSimulator()
    return _default_simulator
