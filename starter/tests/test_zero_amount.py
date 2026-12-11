
import sqlite3

from kbqa.cleaning import _SCHEMA
from kbqa.tools import DataTools


def test_zero_amount_rows_are_not_sales(tmp_path):
    # 1. 在 pytest 临时目录中创建独立数据库
    db_path = tmp_path / "zero_amount_test.db"
    conn = sqlite3.connect(db_path)
    conn.executescript(_SCHEMA)

    # 2. 插入最小必要的门店和商品信息
    conn.execute(
        "INSERT INTO stores VALUES (?, ?, ?, ?)",
        ("S01", "测试门店", "测试品类", "测试区域"),
    )
    conn.execute(
        "INSERT INTO products VALUES (?, ?, ?, ?)",
        ("P01", "测试商品", "测试分类", 50.0),
    )

    # 3. 插入正常销售、退款和零金额记录
    conn.executemany(
        """
        INSERT INTO sales_clean
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            ("A001", "2026-06-01", "S01", "P01", 2, 10000, "cash", 0),
            ("A002", "2026-05-31", "S01", "P01", 3, 0, "cash", 0),
            ("A003", "2026-06-01", "S01", "P01", 1, -2000, "cash", 1),
            ("A004", "2026-06-02", "S01", "P01", 5, 0, "cash", 0),
        ],
    )
    conn.commit()
    conn.close()

    # 4. 使用正式的 DataTools 查询逻辑
    tools = DataTools(db_path)

    try:
        assert tools.valid_sales_rows() == 1

        metrics = tools.query_metrics("2026-06-01", "2026-06-02")
        assert metrics["net_revenue"] == 80.0
        assert metrics["refund_amount"] == 20.0
        assert metrics["orders"] == 1
        assert metrics["aov"] == 80.0
        assert metrics["qty"] == 1

        daily = tools.daily_metrics("2026-06-01", "2026-06-02")
        assert daily["days"][0]["orders"] == 1
        assert daily["days"][1]["orders"] == 0
        assert daily["days"][1]["aov"] is None

        payment = tools.payment_mix("2026-06-01", "2026-06-02")
        assert payment["payments"]["cash"]["orders"] == 1
        assert payment["payments"]["cash"]["qty"] == 1

        products = tools.top_products("2026-06-01", "2026-06-02")
        assert products["products"][0]["orders"] == 1
        assert products["products"][0]["qty"] == 1

        assert tools.first_sale_date("P01") == "2026-06-01"

        price = tools.unit_price_check("P01", "2026-06-01", "2026-06-02")
        assert price["rows"] == 1
        assert price["latest_price"] == 50.0

    finally:
        tools.close()
