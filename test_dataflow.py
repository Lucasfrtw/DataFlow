import csv
import tempfile
import unittest
from pathlib import Path
from dataflow import process

class Tests(unittest.TestCase):
    def test_sample(self):
        with tempfile.TemporaryDirectory() as d:
            output=Path(d)
            result=process(Path(__file__).parent/'samples/customers.csv',output)
            self.assertEqual(result,{'input_rows':6,'accepted_rows':3,'rejected_rows':3,'accepted_amount':'415.49'})
            with (output/'clean.csv').open() as f: self.assertEqual(next(csv.DictReader(f))['email'],'avery@example.com')
    def test_schema_and_formula(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d); source=folder/'input.csv'; source.write_text('wrong\nvalue\n')
            with self.assertRaises(ValueError): process(source,folder/'out')
            source.write_text('customer_id,name,email,amount\n1,=1+1,a@example.com,2.00\n')
            process(source,folder/'out')
            self.assertIn("'=1+1",(folder/'out/clean.csv').read_text())
    def test_invalid_decimal(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d); source=folder/'input.csv';source.write_text('customer_id,name,email,amount\n1,A,a@example.com,NaN\n2,B,b@example.com,1.999\n')
            self.assertEqual(process(source,folder/'out')['rejected_rows'],2)

    def test_duplicate_header_and_existing_outputs(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d);source=folder/'input.csv';out=folder/'out'
            source.write_text('customer_id,name,email,email,amount\n1,A,a@example.com,b@example.com,1\n')
            with self.assertRaises(ValueError):process(source,out)
            source.write_text('customer_id,name,email,amount\n1,A,a@example.com,1\n')
            process(source,out)
            before=(out/'clean.csv').read_bytes()
            with self.assertRaises(FileExistsError):process(source,out)
            self.assertEqual((out/'clean.csv').read_bytes(),before)

    def test_multiline_row_numbers_and_invalid_csv(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d);source=folder/'input.csv'
            source.write_text('customer_id,name,email,amount\n1,"A\nB",a@example.com,1\n2,C,invalid,2\n')
            process(source,folder/'out')
            with (folder/'out/rejected.csv').open(newline='') as f:
                self.assertEqual(next(csv.DictReader(f))['line'],'4')
            source.write_text('customer_id,name,email,amount\n1,"broken,a@example.com,1\n')
            with self.assertRaises(csv.Error):process(source,folder/'bad')
            self.assertFalse((folder/'bad').exists())

if __name__=='__main__': unittest.main()
