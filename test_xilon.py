import csv
import math
from pathlib import Path
import subprocess
import tempfile
import unittest


class Simulator(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.folder = Path(temp.name)
        cls.exe = cls.folder / 'xilon'
        source = Path(__file__).resolve().with_name('C++ code')
        subprocess.run(['g++', '-std=c++17', '-Wall', '-Wextra', '-O2',
                        '-x', 'c++', source, '-o', cls.exe], check=True)
        cls.normal = cls.simulate('normal')
        cls.fault = cls.simulate('fault', '--stuck-valve')

    @classmethod
    def simulate(cls, name, *args):
        path = cls.folder / name
        path.mkdir()
        subprocess.run([cls.exe, *args], cwd=path, check=True, stdout=subprocess.PIPE)
        with (path / 'xilon_final_report.csv').open() as stream:
            rows = csv.reader(stream)
            if next(rows) != 'Time,Mach,Tesla,T_Nose,T_Tail,Fuel,Safety_Mode'.split(','):
                raise ValueError('Unexpected CSV header')
            return [tuple(map(float, row)) for row in rows]

    def test_data(self):
        for rows in (self.normal, self.fault):
            self.assertEqual(len(rows), 10001)
            reserve = 25
            for i, row in enumerate(rows):
                t, mach, field, nose, tail, fuel, flag = row
                self.assertTrue(all(map(math.isfinite, row)))
                self.assertAlmostEqual(t, i / 100)
                self.assertAlmostEqual(mach, 36 - i * .0026)
                self.assertTrue(0 <= fuel <= reserve)
                reserve = fuel
                self.assertIn(flag, (0, 1))

    def test_field(self):
        for rows in (self.normal, self.fault):
            fields = [r[2] for r in rows]
            self.assertEqual((min(fields), max(fields)), (1.2, 6))

    def test_normal(self):
        self.assertFalse(any(row[-1] for row in self.normal))
        self.assertAlmostEqual(self.normal[-1][5], 22.8275, delta=.001)
        self.assertAlmostEqual(max(r[3] for r in self.normal), 2833.91, delta=.1)

    def test_fault_and_recovery(self):
        first = next(i for i, row in enumerate(self.fault) if row[-1])
        before, active = self.fault[first-1:first+1]
        self.assertGreater(before[3], 2700)
        self.assertGreater(active[2], before[2])
        self.assertEqual(self.normal[first][-1], 0)
        recovery = next(i for i in range(first+1, len(self.fault)) if not self.fault[i][-1])
        self.assertLess(self.fault[recovery][2], self.fault[recovery-1][2])

    def test_all_safety_transitions(self):
        for previous, current in zip(self.fault, self.fault[1:]):
            # The CSV rounds the prior temperature, so equality is ambiguous.
            if previous[3] != 2700:
                self.assertEqual(current[-1], int(previous[3] > 2700), current[0])
            if current[1] <= 25 and current[5] >= 3:
                delta = 0.05 if current[-1] else -0.02
                expected = min(6, max(1.2, previous[2] + delta))
                self.assertAlmostEqual(current[2], expected, msg=str(current[0]))

    def test_repeat(self):
        self.assertEqual(self.normal, self.simulate('repeat'))
        self.assertEqual(self.fault, self.simulate('repeat_fault', '--stuck-valve'))

    def test_invalid_option(self):
        result = subprocess.run([self.exe, '--invalid'], cwd=self.folder, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertFalse((self.folder / 'xilon_final_report.csv').exists())

    def test_csv_error(self):
        path = self.folder / 'error'
        (path / 'xilon_final_report.csv').mkdir(parents=True)
        result = subprocess.run([self.exe], cwd=path, capture_output=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn(b'CSV', result.stderr)


if __name__ == '__main__':
    unittest.main()
