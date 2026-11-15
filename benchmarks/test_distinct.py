import unittest
from timeit import Timer

import agate


def linear_distinct(table):
    """
    Reference implementation: the original linear-scan deduplication,
    operating on the table's cast rows.
    """
    uniques = []
    rows = []

    for row in table.rows:
        k = tuple(row)

        if k not in uniques:
            uniques.append(k)
            rows.append(row)

    return rows


class TestTableDistinct(unittest.TestCase):
    def setUp(self):
        # 10000 rows with 1000 unique keys, so the linear reference scans
        # ~5 million key comparisons.
        self.rows = [(i % 1000, 'text{}'.format(i % 1000)) for i in range(10000)]

        column_names = ['number', 'text']
        column_types = [agate.Number(), agate.Text()]

        self.table = agate.Table(self.rows, column_names, column_types)

    def test_distinct(self):
        def test():
            self.table.distinct()

        results = Timer(test).repeat(10, 1)

        min_time = min(results)

        self.assertLess(min_time, 5)

    def test_distinct_vs_linear(self):
        """
        The set-based implementation must be at least an order of magnitude
        faster than the original linear scan on 10000 rows.
        """
        def test_set():
            self.table.distinct()

        def test_linear():
            linear_distinct(self.table)

        set_time = min(Timer(test_set).repeat(10, 1))
        linear_time = min(Timer(test_linear).repeat(3, 1))

        print('\ndistinct (set-based): {:.4f}s'.format(set_time))
        print('distinct (linear reference): {:.4f}s'.format(linear_time))
        print('speedup: {:.1f}x'.format(linear_time / set_time))

        self.assertLess(set_time * 10, linear_time)
