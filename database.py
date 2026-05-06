import sqlite3
from datetime import datetime
from typing import List, Dict, Optional, Tuple


class SSQDatabase:
    def __init__(self, db_path: str = "/workspace/ssq.db"):
        self.db_path = db_path
        self.init_database()

    def init_database(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ssq_draw (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                draw_date TEXT NOT NULL,
                draw_number TEXT NOT NULL UNIQUE,
                red1 INTEGER NOT NULL,
                red2 INTEGER NOT NULL,
                red3 INTEGER NOT NULL,
                red4 INTEGER NOT NULL,
                red5 INTEGER NOT NULL,
                red6 INTEGER NOT NULL,
                blue INTEGER NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ssq_prediction (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                predict_date TEXT NOT NULL,
                red1 INTEGER NOT NULL,
                red2 INTEGER NOT NULL,
                red3 INTEGER NOT NULL,
                red4 INTEGER NOT NULL,
                red5 INTEGER NOT NULL,
                red6 INTEGER NOT NULL,
                blue INTEGER NOT NULL,
                note_index INTEGER NOT NULL,
                draw_number TEXT,
                match_red INTEGER DEFAULT 0,
                match_blue INTEGER DEFAULT 0,
                is_analyzed INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()

    def insert_draw(self, draw_date: str, draw_number: str, reds: List[int], blue: int):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO ssq_draw 
                (draw_date, draw_number, red1, red2, red3, red4, red5, red6, blue)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (draw_date, draw_number, reds[0], reds[1], reds[2], reds[3], reds[4], reds[5], blue))
            conn.commit()
        finally:
            conn.close()

    def insert_prediction(self, predict_date: str, reds: List[int], blue: int, note_index: int):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO ssq_prediction 
                (predict_date, red1, red2, red3, red4, red5, red6, blue, note_index)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (predict_date, reds[0], reds[1], reds[2], reds[3], reds[4], reds[5], blue, note_index))
            conn.commit()
        finally:
            conn.close()

    def get_latest_draw(self) -> Optional[Dict]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM ssq_draw ORDER BY draw_number DESC LIMIT 1')
        row = cursor.fetchone()
        conn.close()
        if row:
            return {
                'id': row[0],
                'draw_date': row[1],
                'draw_number': row[2],
                'reds': [row[3], row[4], row[5], row[6], row[7], row[8]],
                'blue': row[9],
                'created_at': row[10]
            }
        return None

    def get_all_draws(self) -> List[Dict]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM ssq_draw ORDER BY draw_number DESC')
        rows = cursor.fetchall()
        conn.close()
        results = []
        for row in rows:
            results.append({
                'id': row[0],
                'draw_date': row[1],
                'draw_number': row[2],
                'reds': [row[3], row[4], row[5], row[6], row[7], row[8]],
                'blue': row[9],
                'created_at': row[10]
            })
        return results

    def get_unanalyzed_predictions(self) -> List[Dict]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM ssq_prediction WHERE is_analyzed = 0 ORDER BY predict_date DESC')
        rows = cursor.fetchall()
        conn.close()
        results = []
        for row in rows:
            results.append({
                'id': row[0],
                'predict_date': row[1],
                'reds': [row[2], row[3], row[4], row[5], row[6], row[7]],
                'blue': row[8],
                'note_index': row[9],
                'draw_number': row[10],
                'match_red': row[11],
                'match_blue': row[12],
                'is_analyzed': row[13],
                'created_at': row[14]
            })
        return results

    def update_prediction_analysis(self, pred_id: int, draw_number: str, match_red: int, match_blue: int):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE ssq_prediction 
            SET draw_number = ?, match_red = ?, match_blue = ?, is_analyzed = 1
            WHERE id = ?
        ''', (draw_number, match_red, match_blue, pred_id))
        conn.commit()
        conn.close()
