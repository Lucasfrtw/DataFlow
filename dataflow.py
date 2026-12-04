import argparse
import csv
import json
import re
from pathlib import Path
from decimal import Decimal, InvalidOperation

FIELDS = ('customer_id', 'name', 'email', 'amount')
EMAIL = re.compile(r'[^\s@]+@[^\s@]+\.[^\s@]+')

def process(source: Path, output: Path) -> dict:
    output = output.resolve()
    if source.resolve() in {output / x for x in ('clean.csv','rejected.csv','report.json')}:
        raise ValueError('Input must not be an output file')
    accepted, rejected, seen = [], [], set()
    total = Decimal('0')
    with source.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames) or not set(FIELDS).issubset(reader.fieldnames):
            raise ValueError('Required columns: ' + ', '.join(FIELDS))
        for line, raw in enumerate(reader, start=2):
            row = {key: (raw.get(key) or '').strip() for key in FIELDS}
            row['email'] = row['email'].lower()
            reasons = []
            if None in raw: reasons.append('unexpected columns')
            if any(raw.get(key) is None for key in FIELDS): reasons.append('missing columns')
            if not row['customer_id']: reasons.append('missing customer_id')
            if not row['name']: reasons.append('missing name')
            if not EMAIL.fullmatch(row['email']): reasons.append('invalid email')
            try:
                amount = Decimal(row['amount'])
                if not amount.is_finite() or not Decimal('0') <= amount <= Decimal('999999999.99') or amount != amount.quantize(Decimal('.01')):
                    raise InvalidOperation
            except (InvalidOperation, ValueError):
                reasons.append('invalid amount')
            if row['customer_id'] in seen: reasons.append('duplicate customer_id')
            if reasons:
                rejected.append({'line':line, **row, 'reason':'; '.join(reasons)})
                continue
            seen.add(row['customer_id'])
            row['amount'] = format(amount,'.2f')
            total += amount
            accepted.append(row)
    report = {'input_rows':len(accepted)+len(rejected),'accepted_rows':len(accepted),'rejected_rows':len(rejected),'accepted_amount':format(total,'.2f')}
    output.mkdir(parents=True, exist_ok=True)
    for filename in ('clean.csv','rejected.csv','report.json'):
        if (output/filename).exists():
            raise FileExistsError(f'Output already exists: {output/filename}')
    def safe(value):
        return "'"+value if isinstance(value,str) and value.startswith(('=','+','-','@','\t','\r','\n')) else value
    for filename, fields, rows in [('clean.csv',FIELDS,accepted),('rejected.csv',('line',*FIELDS,'reason'),rejected)]:
        with (output/filename).open('x',encoding='utf-8',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows({k:safe(v) for k,v in row.items()} for row in rows)
    with (output/'report.json').open('x',encoding='utf-8') as f:
        f.write(json.dumps(report,indent=2)+'\n')
    return report

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path);parser.add_argument('--output',type=Path,default=Path('output'))
    args=parser.parse_args()
    try: print(json.dumps(process(args.source,args.output),indent=2))
    except (OSError,ValueError,csv.Error) as exc: parser.exit(1,f'Error: {exc}\n')

if __name__=='__main__': main()
