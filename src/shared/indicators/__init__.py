"""
Technical Indicators Library for Quantitative Trading System

This module provides comprehensive technical indicator calculations across 8 categories:
- Trend Indicators (12)
- Momentum Indicators (10)
- Volatility Indicators (6)
- Volume Indicators (5)
- Channel Indicators (4)
- Support/Resistance Indicators (4)
- Composite Indicators (4)
- Advanced Indicators (2)

Total: 47 technical indicators for sophisticated trading strategy development.
"""

from .factory import IndicatorFactory
from .base.technical_indicator import TechnicalIndicator, IndicatorResult

__version__ = "1.0.0"
__all__ = ["IndicatorFactory", "TechnicalIndicator", "IndicatorResult"]