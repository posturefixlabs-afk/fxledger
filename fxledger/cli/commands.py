"""Argument parsing and CLI command dispatch."""
import argparse
from decimal import Decimal

from fxledger.models.position import Position
from fxledger.models.money import decimal_value
from fxledger.services.analytics import portfolio_allocation, risk_reward
from fxledger.services.market import MarketService
from fxledger.storage.database import Database
from fxledger.storage.repositories import Repository


def build_parser():
    parser = argparse.ArgumentParser(prog="fxledger", description="Multi-currency market and portfolio CLI")
    parser.add_argument("--offline", action="store_true", help="use bundled fixtures; never access the network")
    parser.add_argument("--db-path", help="SQLite database path (overrides FXLEDGER_DB_PATH)")
    commands = parser.add_subparsers(dest="command", required=True)

    price = commands.add_parser("price", help="retrieve an asset price")
    price.add_argument("symbol", help="CoinGecko asset ID, e.g. bitcoin")
    price.add_argument("--quote", default="USD")

    convert = commands.add_parser("convert", help="convert between fiat currencies")
    convert.add_argument("amount")
    convert.add_argument("base")
    convert.add_argument("quote")

    portfolio = commands.add_parser("portfolio", help="manage and analyze portfolio positions")
    portfolio_commands = portfolio.add_subparsers(dest="portfolio_action", required=True)
    add = portfolio_commands.add_parser("add", help="add or replace a position")
    add.add_argument("symbol")
    add.add_argument("quantity")
    add.add_argument("--currency", default="USD")
    add.add_argument("--cost-basis", help="per-unit purchase cost in the position currency")
    remove = portfolio_commands.add_parser("remove", help="remove a position")
    remove.add_argument("symbol")
    portfolio_commands.add_parser("list", help="list positions")
    summary = portfolio_commands.add_parser("summary", help="value positions and show allocation")
    summary.add_argument("--base", default="USD")

    risk = commands.add_parser("risk", help="calculate a planned position's risk/reward")
    risk.add_argument("--entry", required=True)
    risk.add_argument("--stop", required=True)
    risk.add_argument("--target", required=True)
    risk.add_argument("--quantity", default="1")

    alert = commands.add_parser("alert", help="manage price alerts")
    alert_commands = alert.add_subparsers(dest="alert_action", required=True)
    alert_add = alert_commands.add_parser("add")
    alert_add.add_argument("symbol")
    alert_add.add_argument("threshold")
    alert_add.add_argument("--direction", choices=("above", "below"), required=True)
    alert_add.add_argument("--quote", default="USD")
    alert_commands.add_parser("list")
    commands.add_parser("alert-check", help="check enabled alerts against current prices")

    history = commands.add_parser("history", help="show stored price observations")
    history.add_argument("--symbol")
    history.add_argument("--limit", type=int, default=20)
    return parser


def _services(args):
    database = Database(args.db_path)
    return MarketService(offline=args.offline), Repository(database)


def _fmt(value):
    return format(value, "f")


def dispatch(args):
    market, repo = _services(args)

    if args.command == "price":
        snapshot = market.get_price(args.symbol, args.quote)
        repo.save_price(snapshot)
        print(f"{snapshot.symbol}: {_fmt(snapshot.price)} {snapshot.currency} ({snapshot.source}; {snapshot.retrieved_at})")
        return 0

    if args.command == "convert":
        amount = decimal_value(args.amount, "amount")
        if amount < 0:
            raise ValueError("amount cannot be negative")
        rate = market.get_rate(args.base, args.quote)
        result = amount * rate
        print(f"{_fmt(amount)} {args.base.upper()} = {_fmt(result)} {args.quote.upper()} (rate: {_fmt(rate)})")
        return 0

    if args.command == "portfolio":
        if args.portfolio_action == "add":
            position = Position(args.symbol, Decimal(args.quantity), args.currency,
                                None if args.cost_basis is None else Decimal(args.cost_basis))
            repo.save_position(position)
            print(f"Saved position: {position.symbol} {position.quantity} {position.currency}")
            return 0
        if args.portfolio_action == "remove":
            if not repo.remove_position(args.symbol):
                print("Position not found.")
                return 1
            print(f"Removed {args.symbol.lower()}.")
            return 0
        positions = repo.list_positions()
        if args.portfolio_action == "list":
            if not positions:
                print("Portfolio is empty.")
            for position in positions:
                cost = "not recorded" if position.cost_basis is None else _fmt(position.cost_basis)
                print(f"{position.symbol}: {position.quantity} units; currency={position.currency}; cost_basis={cost}")
            return 0
        if not positions:
            print("Portfolio is empty.")
            return 0
        base = args.base.upper()
        values, rows = {}, []
        for position in positions:
            snapshot = market.get_price(position.symbol, position.currency)
            repo.save_price(snapshot)
            conversion_rate = market.get_rate(position.currency, base)
            value = snapshot.price * position.quantity * conversion_rate
            values[position.symbol] = value
            pnl = None if position.cost_basis is None else (snapshot.price - position.cost_basis) * position.quantity * conversion_rate
            rows.append((position, value, pnl))
        allocations = portfolio_allocation(values)
        total = sum(values.values(), Decimal("0"))
        for position, value, pnl in rows:
            pnl_text = "P/L unavailable" if pnl is None else f"P/L={_fmt(pnl)} {base}"
            print(f"{position.symbol}: value={_fmt(value)} {base}; allocation={_fmt(allocations[position.symbol])}%; {pnl_text}")
        print(f"TOTAL: {_fmt(total)} {base}")
        return 0

    if args.command == "risk":
        result = risk_reward(args.entry, args.stop, args.target, args.quantity)
        print(f"Risk: {_fmt(result['total_risk'])}")
        print(f"Potential reward: {_fmt(result['potential_reward'])}")
        print(f"Risk/reward: 1:{_fmt(result['ratio'])}")
        print("Scenario calculation only; not a forecast or probability of success.")
        return 0

    if args.command == "alert":
        if args.alert_action == "add":
            threshold = Decimal(args.threshold)
            if threshold <= 0:
                raise ValueError("threshold must be greater than zero")
            alert_id = repo.add_alert(args.symbol, threshold, args.direction, args.quote)
            print(f"Created alert #{alert_id}.")
            return 0
        for alert in repo.list_alerts():
            print(f"#{alert['id']} {alert['symbol']} {alert['direction']} {_fmt(Decimal(alert['threshold']))} {alert['currency']} enabled={bool(alert['enabled'])}")
        return 0

    if args.command == "alert-check":
        alerts = repo.list_alerts(enabled_only=True)
        if not alerts:
            print("No enabled alerts.")
            return 0
        triggered = 0
        for alert in alerts:
            snapshot = market.get_price(alert["symbol"], alert["currency"])
            repo.save_price(snapshot)
            threshold = Decimal(alert["threshold"])
            hit = snapshot.price >= threshold if alert["direction"] == "above" else snapshot.price <= threshold
            print(f"#{alert['id']} {alert['symbol']}: {_fmt(snapshot.price)} {snapshot.currency}; threshold {_fmt(threshold)} — {'TRIGGERED' if hit else 'not triggered'}")
            triggered += int(hit)
        print(f"{triggered} alert(s) triggered.")
        return 0

    if args.command == "history":
        if args.limit < 1 or args.limit > 1000:
            raise ValueError("limit must be between 1 and 1000")
        rows = repo.price_history(args.symbol, args.limit)
        if not rows:
            print("No price history found.")
        for row in rows:
            print(f"{row['retrieved_at']} {row['symbol']} {_fmt(Decimal(row['price']))} {row['currency']} [{row['source']}]")
        return 0

    raise ValueError("unknown command")
