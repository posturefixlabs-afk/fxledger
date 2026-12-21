"""Repository methods for positions, price history and alerts."""
from decimal import Decimal

from fxledger.models.position import Position
from fxledger.services.market import PriceSnapshot


class Repository:
    def __init__(self, database):
        self.database = database

    def save_position(self, position):
        with self.database.connect() as conn:
            conn.execute(
                """INSERT INTO positions(symbol, quantity, currency, cost_basis)
                   VALUES (?, ?, ?, ?)
                   ON CONFLICT(symbol) DO UPDATE SET
                   quantity=excluded.quantity, currency=excluded.currency,
                   cost_basis=excluded.cost_basis""",
                (position.symbol, str(position.quantity), position.currency,
                 None if position.cost_basis is None else str(position.cost_basis)),
            )

    def remove_position(self, symbol):
        with self.database.connect() as conn:
            cursor = conn.execute("DELETE FROM positions WHERE symbol=?", (symbol.lower(),))
            return cursor.rowcount > 0

    def list_positions(self):
        with self.database.connect() as conn:
            rows = conn.execute("SELECT * FROM positions ORDER BY symbol").fetchall()
        return [Position(row["symbol"], Decimal(row["quantity"]), row["currency"],
                         None if row["cost_basis"] is None else Decimal(row["cost_basis"]))
                for row in rows]

    def save_price(self, snapshot: PriceSnapshot):
        with self.database.connect() as conn:
            conn.execute(
                """INSERT INTO price_history(symbol, price, currency, source, retrieved_at)
                   VALUES (?, ?, ?, ?, ?)""",
                (snapshot.symbol, str(snapshot.price), snapshot.currency,
                 snapshot.source, snapshot.retrieved_at),
            )

    def price_history(self, symbol=None, limit=20):
        query = "SELECT * FROM price_history"
        params = []
        if symbol:
            query += " WHERE symbol=?"
            params.append(symbol.lower())
        query += " ORDER BY id DESC LIMIT ?"
        params.append(int(limit))
        with self.database.connect() as conn:
            return [dict(row) for row in conn.execute(query, params).fetchall()]

    def add_alert(self, symbol, threshold, direction, currency):
        with self.database.connect() as conn:
            cursor = conn.execute(
                "INSERT INTO alerts(symbol, threshold, direction, currency) VALUES (?, ?, ?, ?)",
                (symbol.lower(), str(threshold), direction, currency.upper()),
            )
            return cursor.lastrowid

    def list_alerts(self, enabled_only=False):
        query = "SELECT * FROM alerts"
        if enabled_only:
            query += " WHERE enabled=1"
        query += " ORDER BY id"
        with self.database.connect() as conn:
            return [dict(row) for row in conn.execute(query).fetchall()]
