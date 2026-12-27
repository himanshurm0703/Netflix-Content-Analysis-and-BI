"""Create a portable MySQL script from the seven cleaned CSVs."""
import csv
import re
from pathlib import Path

base = Path(__file__).resolve().parent
counts = dict(netflix=8807, netflix_content_costs=8807, netflix_viewership=8807,
              show_actor=64124, show_country=10012, show_director=6977, show_genre=19323)
schema = (base / 'schema.sql').read_text(encoding='utf8')
statements = [schema, 'START TRANSACTION;']

def literal(value):
    if not value:
        return 'NULL'
    if any(c in value for c in '\\\r\n\0'):
        return "CONVERT(X'" + value.encode().hex() + "' USING utf8mb4)"
    return "'" + value.replace("'", "''") + "'"

for table, expected in counts.items():
    definition = schema.split('CREATE TABLE ' + table + ' (')[1].split('PRIMARY KEY')[0]
    columns = re.findall(r'`(\w+)`', definition)
    with (base.parent / 'data' / 'cleaned' / (table + '.csv')).open(
            encoding='utf-8-sig', newline='') as src:
        reader = csv.reader(src)
        if next(reader) != columns:
            raise ValueError('Invalid header in ' + table)
        rows = list(reader)
    if len(rows) != expected or any(len(row) != len(columns) for row in rows):
        raise ValueError('Unexpected CSV shape in ' + table)
    for start in range(0,len(rows),40):
        values = ['(' + ','.join(map(literal,row)) + ')' for row in rows[start:start+40]]
        statements.append('INSERT INTO ' + table + ' VALUES ' + ','.join(values) + ';')
statements.append('COMMIT;')
(base / '02_import.sql').write_text('\n'.join(statements)+'\n',encoding='utf8')
