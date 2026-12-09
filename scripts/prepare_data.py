import argparse
import pandas as pd

def prepare(raw):
    d = raw.drop_duplicates().copy()
    d.columns = d.columns.str.strip()
    for col in ['Name', 'Allegiances']:
        if col not in d:
            raise ValueError('Missing column: ' + col)
    d['name'] = d['Name'].fillna('').astype(str).str.strip()
    d = d[d['name'].ne('')].copy()
    d['house'] = d['Allegiances'].fillna('Unknown').astype(str).str.strip().str.replace(r'^House\s+', '', regex=True).replace({'': 'Unknown', 'None': 'No allegiance'})
    fields = {'Death Year':'year', 'Book of Death':'book', 'Death Chapter':'chapter', 'Book Intro Chapter':'intro', 'Gender':'gender', 'Nobility':'noble'}
    for old, new in fields.items():
        d[new] = pd.to_numeric(d[old], errors='coerce') if old in d else float('nan')
    d['dead'] = d[['year','book','chapter']].notna().any(axis=1)
    d['death_type'] = d['Death Type'].fillna('Unknown') if 'Death Type' in d else 'Unknown'
    d['region'] = d['Region'].fillna('Unknown') if 'Region' in d else 'Unknown'
    d['id'] = ['C' + str(i+1).zfill(4) for i in range(len(d))]
    return d[['id','name','house','year','book','chapter','intro','gender','noble','dead','death_type','region']]

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('input')
    parser.add_argument('output')
    args = parser.parse_args()
    raw = pd.read_csv(args.input, encoding='utf-8-sig', keep_default_na=False)
    clean = prepare(raw)
    clean.to_csv(args.output, index=False, encoding='utf-8')
    print({'input_rows':len(raw), 'output_rows':len(clean), 'recorded_deaths':int(clean.dead.sum())})
