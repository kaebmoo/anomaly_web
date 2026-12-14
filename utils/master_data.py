# anomaly_web/utils/master_data.py
"""
Master data (หน่วยงาน / product / GL ฯลฯ) ที่ผู้ใช้ upload เอง
แล้วเอามา left join เติมคอลัมน์คำอธิบายให้รายงานหลังคำนวณ anomaly เสร็จแล้ว

กติกาเรื่องตัวเลข: join ได้แค่ "เพิ่มคอลัมน์" ห้ามเพิ่ม/ลดแถว
- left join เท่านั้น (แถวรายงานไม่หาย)
- key ใน master ต้องไม่ซ้ำ (กันแถวรายงานถูกคูณ)
- หลัง join ตรวจซ้ำว่าจำนวนแถวและผลรวมทุกคอลัมน์ตัวเลขเท่าเดิม ไม่เท่าให้ raise
"""

import json
import os
import uuid
from datetime import datetime

import numpy as np
import pandas as pd
from filelock import FileLock
from werkzeug.utils import secure_filename

from .csv_io import read_any

NOT_FOUND = '(ไม่พบใน master)'


def normalize_key(series):
    """แปลง key เป็น string เทียบกันได้: strip ช่องว่าง, 101.0 -> 101, NaN -> ''"""
    s = series.astype(str).str.strip()
    s = s.str.replace(r'^(-?\d+)\.0+$', r'\1', regex=True)
    return s.mask(series.isna() | s.isin(['nan', 'None', 'NaT']), '')


class MasterStore:
    """เก็บไฟล์ master ไว้ใน folder + metadata ใน _masters.json"""

    def __init__(self, folder):
        self.folder = folder
        os.makedirs(folder, exist_ok=True)
        self.meta_file = os.path.join(folder, '_masters.json')
        self.lock = FileLock(self.meta_file + '.lock')

    def _load(self):
        with self.lock:
            if not os.path.exists(self.meta_file):
                return {}
            with open(self.meta_file, 'r', encoding='utf-8') as f:
                return json.load(f)

    def _save(self, meta):
        with self.lock:
            with open(self.meta_file, 'w', encoding='utf-8') as f:
                json.dump(meta, f, ensure_ascii=False, indent=2)

    def list(self):
        return sorted(self._load().values(), key=lambda m: m['uploaded_at'], reverse=True)

    def get(self, master_id):
        return self._load().get(master_id)

    def save(self, file_storage, name):
        """บันทึกไฟล์ master ใหม่ -> metadata; อ่านไม่ได้ให้ลบไฟล์ทิ้งแล้ว raise"""
        master_id = str(uuid.uuid4())
        filename = secure_filename(file_storage.filename) or 'master.csv'
        path = os.path.join(self.folder, f'{master_id}_{filename}')
        file_storage.save(path)
        try:
            df = read_any(path, dtype=str)
        except Exception:
            os.remove(path)
            raise
        if df.empty or len(df.columns) < 2:
            os.remove(path)
            raise ValueError('ไฟล์ master ต้องมีอย่างน้อย 2 คอลัมน์ (key + คำอธิบาย) และมีข้อมูล')

        info = {
            'master_id': master_id,
            'name': (name or '').strip() or file_storage.filename,
            'original_filename': file_storage.filename,
            'filepath': path,
            'columns': [str(c) for c in df.columns],
            'row_count': len(df),
            'uploaded_at': datetime.now().isoformat(timespec='seconds'),
        }
        meta = self._load()
        meta[master_id] = info
        self._save(meta)
        return info

    def delete(self, master_id):
        meta = self._load()
        info = meta.pop(master_id, None)
        if not info:
            return False
        if os.path.exists(info['filepath']):
            os.remove(info['filepath'])
        self._save(meta)
        return True

    def load_df(self, master_id):
        info = self.get(master_id)
        if not info:
            raise ValueError(f'ไม่พบ master id {master_id} (อาจถูกลบไปแล้ว) กรุณาเลือก master ใหม่')
        return info, read_any(info['filepath'], dtype=str)


def _prepare_master(master, master_keys, columns, master_name):
    """เลือกคอลัมน์ + normalize key + ตรวจ key ซ้ำ -> DataFrame ที่ key ไม่ซ้ำแน่นอน"""
    missing = [c for c in master_keys + columns if c not in master.columns]
    if missing:
        raise ValueError(f'master "{master_name}" ไม่มีคอลัมน์: {", ".join(missing)}')

    m = master[list(dict.fromkeys(master_keys + columns))].copy()
    for k in master_keys:
        m[k] = normalize_key(m[k])

    dup = m[m.duplicated(master_keys, keep=False)]
    # แถวซ้ำที่ทุกคอลัมน์เหมือนกันเป๊ะไม่ทำให้ผลต่าง ตัดทิ้งได้; ซ้ำแต่ค่าต่างกันคือ key ซ้ำจริง
    m = m.drop_duplicates()
    conflict = m[m.duplicated(master_keys, keep=False)]
    if not conflict.empty:
        sample = conflict[master_keys].drop_duplicates().head(10).astype(str).agg(' + '.join, axis=1).tolist()
        raise ValueError(
            f'master "{master_name}" มี key ซ้ำแต่ค่าไม่เหมือนกัน {conflict[master_keys].drop_duplicates().shape[0]} key '
            f'(join แล้วแถวรายงานจะถูกคูณ ตัวเลขจะไม่ตรง) ตัวอย่าง: {", ".join(sample)}'
        )
    return m, len(dup)


def check_enrichment(report_keys_df, enrichment, store):
    """ตรวจก่อนรัน: % ที่ match ได้ (นับตาม key ที่ไม่ซ้ำในข้อมูล) + key ที่ไม่พบ"""
    info, master = store.load_df(enrichment['master_id'])
    report_keys, master_keys = enrichment['report_keys'], enrichment['master_keys']
    m, _ = _prepare_master(master, master_keys, enrichment.get('columns', []), info['name'])

    left = report_keys_df[report_keys].drop_duplicates().copy()
    for k in report_keys:
        left[k] = normalize_key(left[k])
    left = left.drop_duplicates()
    keys_m = m[master_keys].set_axis(report_keys, axis=1).assign(_hit=True)
    hit = left.merge(keys_m, on=report_keys, how='left')['_hit'].notna().to_numpy()
    unmatched = left[~hit].head(20).astype(str).agg(' + '.join, axis=1).tolist()
    return {
        'master_name': info['name'],
        'distinct_keys': len(left),
        'matched_keys': int(hit.sum()),
        'match_pct': round(100 * hit.mean(), 2) if len(left) else 0.0,
        'unmatched_sample': unmatched,
    }


def _numeric_sums(df):
    return df.select_dtypes('number').sum()


def enrich(df, enrichments, store, label='report'):
    """
    เติมคอลัมน์จาก master ให้ df (left join ทีละ master)
    ข้าม enrichment ที่ df ไม่มี report key ครบ (เช่น audit log ที่ไม่มี dimension นั้น)

    Returns: (df ใหม่, รายชื่อคอลัมน์ที่เพิ่ม, แถวสรุปสำหรับชีต Join_Summary)
    """
    if df.empty or not enrichments:
        return df, [], []

    out = df.copy()
    added, summary = [], []
    rows_before, sums_before = len(df), _numeric_sums(df)

    for e in enrichments:
        report_keys, master_keys = e['report_keys'], e['master_keys']
        if not all(k in out.columns for k in report_keys):
            continue
        info, master = store.load_df(e['master_id'])
        m, dup_rows = _prepare_master(master, master_keys, e['columns'], info['name'])

        # ตั้งชื่อคอลัมน์ใหม่ไม่ให้ชนของเดิม
        rename = {}
        for c in e['columns']:
            new = c
            if new in out.columns or new in rename.values():
                new = f"{c}_{info['name']}"
            rename[c] = new
        tmp_keys = [f'__key{i}__' for i in range(len(report_keys))]
        m = m.rename(columns=dict(zip(master_keys, tmp_keys)))
        m = m[tmp_keys + list(rename)].rename(columns=rename)
        new_cols = list(rename.values())

        left = out.copy()
        for k, t in zip(report_keys, tmp_keys):
            left[t] = normalize_key(left[k])
        merged = left.merge(m, on=tmp_keys, how='left', validate='many_to_one', indicator=True)
        merged.index = out.index
        hit = (merged['_merge'] == 'both').to_numpy()
        merged.loc[~hit, new_cols] = NOT_FOUND
        merged = merged.drop(columns=tmp_keys + ['_merge'])

        # วางคอลัมน์ใหม่ต่อท้าย key ตัวสุดท้าย
        cols = [c for c in merged.columns if c not in new_cols]
        pos = max(cols.index(k) for k in report_keys) + 1
        out = merged[cols[:pos] + new_cols + cols[pos:]]

        added += new_cols
        unmatched = out.loc[~hit, report_keys].drop_duplicates()
        summary.append({
            'SHEET': label,
            'MASTER': info['name'],
            'KEYS': ' + '.join(f'{r}={mk}' for r, mk in zip(report_keys, master_keys)),
            'COLUMNS_ADDED': ', '.join(new_cols),
            'ROWS': len(out),
            'ROWS_MATCHED': int(hit.sum()),
            'MATCH_PCT': round(100 * hit.mean(), 2),
            'UNMATCHED_KEYS': len(unmatched),
            'UNMATCHED_SAMPLE': ', '.join(unmatched.head(20).astype(str).agg(' + '.join, axis=1)),
            'MASTER_DUP_ROWS_IGNORED': dup_rows,
        })

    # ตาข่ายสุดท้าย: join ห้ามเปลี่ยนตัวเลข
    sums_after = _numeric_sums(out)[sums_before.index]
    if len(out) != rows_before or not np.allclose(sums_before, sums_after, equal_nan=True):
        raise RuntimeError(f'Join master ทำให้ตัวเลขใน {label} เปลี่ยน ({rows_before} -> {len(out)} แถว) ยกเลิกการสร้างรายงาน')
    for row in summary:
        # checksum = ผลรวมทุกคอลัมน์ตัวเลขของชีต ใช้ยืนยันว่าก่อน/หลัง join เท่ากัน
        row['CHECKSUM_BEFORE'] = float(sums_before.sum())
        row['CHECKSUM_AFTER'] = float(sums_after.sum())
        row['NUMBERS_UNCHANGED'] = 'YES'
    return out, added, summary
