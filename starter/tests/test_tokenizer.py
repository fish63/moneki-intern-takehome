from starter.kbqa.tokenizer import tokenize, content_tokens


def test_chinese_query_is_split():
    tokens = tokenize("外卖订单多久内可以申请退款")

    assert "外卖" in tokens
    assert "订单" in tokens
    assert "退款" in tokens
    assert len(tokens) > 1


def test_business_identifiers_are_preserved():
    tokens = tokenize("KB-001 S03")

    assert "kb-001" in tokens
    assert "s03" in tokens


def test_date_is_preserved():
    tokens = tokenize("2026-06-01 Moneki AI")

    assert "2026-06-01" in tokens
    assert "moneki" in tokens
    assert "ai" in tokens


def test_punctuation_is_removed():
    tokens = tokenize("外卖订单退款！！！")

    assert "外卖" in tokens
    assert "订单" in tokens
    assert "退款" in tokens
    assert "！" not in tokens


def test_content_tokens_filters_stop_chars_but_keeps_meaningful_terms():
    tokens = content_tokens("外卖订单多久内可以申请退款")

    assert "外卖" in tokens
    assert "订单" in tokens
    assert "退款" in tokens

    assert "可以" not in tokens
    assert "内" in tokens
    assert "申请" in tokens