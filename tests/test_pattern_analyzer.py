import sqlite3
import os
from core.pattern_analyzer import PatternAnalyzer


def test_calculate_hyperfocus_score():
    analyzer = PatternAnalyzer(':memory:')
    score = analyzer._calculate_hyperfocus_score(4, 10, [{'start':0,'count':3}])
    assert abs(score - 0.22) < 1e-6

