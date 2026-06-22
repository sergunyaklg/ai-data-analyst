from ai_data_analyst.policy.sql_policy import validate_readonly_sql


def test_allows_select() -> None:
    result = validate_readonly_sql("SELECT sum(revenue) FROM demo.transactions WHERE is_test = 0;")
    assert result.allowed


def test_blocks_delete() -> None:
    result = validate_readonly_sql("DELETE FROM demo.transactions")
    assert not result.allowed


def test_blocks_multiple_statements() -> None:
    result = validate_readonly_sql("SELECT 1; DROP TABLE demo.transactions;")
    assert not result.allowed


def test_blocks_unrestricted_select_star() -> None:
    result = validate_readonly_sql("SELECT * FROM demo.transactions")
    assert not result.allowed
