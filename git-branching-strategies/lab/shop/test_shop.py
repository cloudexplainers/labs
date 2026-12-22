import shop


def test_shop_opens():
    assert "Mug" in shop.main("page")


def test_checkout_total():
    assert "you pay $20.00" in shop.main("price")
