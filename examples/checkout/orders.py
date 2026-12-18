"""Small fictional checkout service. Amounts are integer cents."""


def reserve(stock, sku, units):
    if units <= 0 or stock.get(sku, 0) < units:
        raise ValueError("invalid quantity or insufficient stock")
    stock[sku] -= units


def checkout(stock, sku, units, price, charge):
    reserve(stock, sku, units)
    try:
        receipt = charge(units * price)
    except TimeoutError:
        stock[sku] += units
        raise
    return receipt
