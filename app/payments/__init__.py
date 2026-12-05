"""Подключённые платёжные системы. Свою — добавьте сюда (см. _template.py)."""
from __future__ import annotations

from .base import Field, Invoice, PaymentError, PaymentProvider
from .cryptobot import CryptoBot
from .enot import Enot
from .nowpayments import NowPayments

PROVIDERS: list[type[PaymentProvider]] = [NowPayments, CryptoBot, Enot]

__all__ = ["PROVIDERS", "PaymentProvider", "PaymentError", "Invoice", "Field"]
