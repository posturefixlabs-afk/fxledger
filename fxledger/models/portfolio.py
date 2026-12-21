"""Portfolio collection and pure valuation helpers."""
from dataclasses import dataclass, field
from decimal import Decimal

from .position import Position


@dataclass
class Portfolio:
    positions: list[Position] = field(default_factory=list)

    def add(self, position: Position):
        if not isinstance(position, Position):
            raise TypeError("position must be a Position")
        self.positions = [p for p in self.positions if p.symbol != position.symbol]
        self.positions.append(position)

    def remove(self, symbol: str):
        normalized = symbol.strip().lower()
        before = len(self.positions)
        self.positions = [p for p in self.positions if p.symbol != normalized]
        return len(self.positions) != before

    def quantity_for(self, symbol: str) -> Decimal:
        return sum((p.quantity for p in self.positions if p.symbol == symbol.lower()), Decimal("0"))
