# anomaly_web/test_master_join.py
"""เช็คว่า join master เติมคอลัมน์ได้โดยตัวเลขไม่เปลี่ยน: python3 test_master_join.py"""
import os
import tempfile

import pandas as pd

from utils.master_data import NOT_FOUND, MasterStore, check_enrichment, enrich


class Upload:
    """แทน werkzeug FileStorage ที่ MasterStore.save ใช้"""
    def __init__(self, path):
        self.path, self.filename = path, os.path.basename(path)

    def save(self, dst):
        with open(self.path, 'rb') as src, open(dst, 'wb') as out:
            out.write(src.read())


def add_master(store, tmp, name, text):
    path = os.path.join(tmp, f'{name}.csv')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)
    return store.save(Upload(path), name)['master_id']


def main():
    tmp = tempfile.mkdtemp()
    store = MasterStore(os.path.join(tmp, 'masters'))

    # report: COST_CENTER เป็นตัวเลข (pandas อ่านเป็น int/float) แต่ master เป็น string มีช่องว่าง
    report = pd.DataFrame({
        'COST_CENTER': [101, 102, 103, 101],
        'PRODUCT_KEY': ['P1', 'P2', 'P1', 'P2'],
        '2026-01': [10.5, 20.0, 30.0, 40.0],
        '2026-02': [1.0, 2.0, 3.0, 4.0],
    })

    cc = add_master(store, tmp, 'cc', 'CC_CODE,CC_NAME,DIVISION\n 101 ,ฝ่ายขาย,A\n102,ฝ่ายบัญชี,\n102,ฝ่ายบัญชี,\n')
    prod = add_master(store, tmp, 'prod', 'PROD,SUB,PRODUCT_NAME\nP1,x,โทรศัพท์\nP2,x,อินเทอร์เน็ต\n')

    enrichments = [
        {'master_id': cc, 'report_keys': ['COST_CENTER'], 'master_keys': ['CC_CODE'], 'columns': ['CC_NAME', 'DIVISION']},
        {'master_id': prod, 'report_keys': ['PRODUCT_KEY'], 'master_keys': ['PROD'], 'columns': ['PRODUCT_NAME']},
    ]
    out, added, summary = enrich(report, enrichments, store, label='Crosstab_Report')

    # เพิ่มคอลัมน์ ไม่เพิ่มแถว ตัวเลขเท่าเดิมทุกช่อง
    assert added == ['CC_NAME', 'DIVISION', 'PRODUCT_NAME'], added
    assert list(out.columns) == ['COST_CENTER', 'CC_NAME', 'DIVISION', 'PRODUCT_KEY', 'PRODUCT_NAME', '2026-01', '2026-02'], list(out.columns)
    pd.testing.assert_frame_equal(out[report.columns], report)
    # 101 match แม้ master มีช่องว่าง, 103 ไม่มีใน master, 102 match แต่ DIVISION ว่าง -> ยังว่าง ไม่ใช่ NOT_FOUND
    assert out['CC_NAME'].tolist() == ['ฝ่ายขาย', 'ฝ่ายบัญชี', NOT_FOUND, 'ฝ่ายขาย'], out['CC_NAME'].tolist()
    assert pd.isna(out.loc[1, 'DIVISION']), out.loc[1, 'DIVISION']
    assert summary[0]['ROWS_MATCHED'] == 3 and summary[0]['UNMATCHED_KEYS'] == 1, summary[0]
    assert summary[0]['MASTER_DUP_ROWS_IGNORED'] == 2, summary[0]

    # key ซ้ำแต่ค่าต่างกัน -> ต้องหยุด ไม่ใช่คูณแถว
    bad = add_master(store, tmp, 'bad', 'CC_CODE,CC_NAME\n101,ฝ่ายขาย\n101,ฝ่ายตลาด\n')
    try:
        enrich(report, [{'master_id': bad, 'report_keys': ['COST_CENTER'], 'master_keys': ['CC_CODE'], 'columns': ['CC_NAME']}], store)
        raise AssertionError('duplicate master key should raise')
    except ValueError as e:
        assert 'ซ้ำ' in str(e), e

    # composite key + ชื่อคอลัมน์ชนของเดิม -> ต่อท้ายชื่อ master
    combo = add_master(store, tmp, 'combo', 'CC_CODE,PROD,COST_CENTER\n101,P1,ชื่อซ้ำ\n')
    out2, added2, _ = enrich(report, [{'master_id': combo, 'report_keys': ['COST_CENTER', 'PRODUCT_KEY'],
                                       'master_keys': ['CC_CODE', 'PROD'], 'columns': ['COST_CENTER']}], store)
    assert added2 == ['COST_CENTER_combo'], added2
    assert out2['COST_CENTER_combo'].tolist() == ['ชื่อซ้ำ', NOT_FOUND, NOT_FOUND, NOT_FOUND]

    # ไม่มี report key ในตาราง (เช่น audit log) -> ข้าม ไม่ error
    out3, added3, _ = enrich(report.drop(columns='PRODUCT_KEY'), enrichments[1:], store)
    assert added3 == [] and out3.shape == (4, 3)

    # check ก่อนรัน
    stats = check_enrichment(report, enrichments[0], store)
    assert stats['distinct_keys'] == 3 and stats['matched_keys'] == 2 and stats['unmatched_sample'] == ['103'], stats

    assert store.delete(cc) and store.get(cc) is None
    print('OK test_master_join')


if __name__ == '__main__':
    main()
