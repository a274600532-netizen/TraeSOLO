import requests
from bs4 import BeautifulSoup
import re
from typing import List, Dict, Optional
from datetime import datetime
import time


class SSQCrawler:
    def __init__(self):
        self.base_url = "https://www.zhcw.com/kjxx/ssq/"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }

    def fetch_page(self, url: str) -> Optional[str]:
        try:
            time.sleep(1)
            response = requests.get(url, headers=self.headers, timeout=30)
            response.encoding = 'utf-8'
            if response.status_code == 200:
                return response.text
        except Exception as e:
            print(f"抓取失败: {e}")
        return None

    def parse_latest_draw(self, html: str) -> Optional[Dict]:
        soup = BeautifulSoup(html, 'html.parser')
        
        try:
            draw_info = soup.find('div', class_='kjqbox')
            if not draw_info:
                return None

            draw_number = draw_info.find('h1')
            if draw_number:
                draw_number_text = draw_number.get_text().strip()
                draw_number_match = re.search(r'(\d+)', draw_number_text)
                if draw_number_match:
                    draw_number = draw_number_match.group(1)
                else:
                    draw_number = draw_number_text

            draw_date_text = None
            date_match = re.search(r'(\d{4}-\d{2}-\d{2})', str(draw_info))
            if date_match:
                draw_date_text = date_match.group(1)

            balls = []
            red_balls = []
            blue_ball = None

            ball_tags = draw_info.find_all('li')
            for tag in ball_tags:
                ball_text = tag.get_text().strip()
                if ball_text.isdigit():
                    balls.append(int(ball_text))

            if len(balls) >= 7:
                red_balls = balls[:6]
                blue_ball = balls[6]

            if red_balls and blue_ball and draw_number:
                if not draw_date_text:
                    draw_date_text = datetime.now().strftime('%Y-%m-%d')
                
                return {
                    'draw_number': draw_number,
                    'draw_date': draw_date_text,
                    'reds': sorted(red_balls),
                    'blue': blue_ball
                }
        except Exception as e:
            print(f"解析最新开奖数据失败: {e}")
        
        return None

    def parse_history_draws(self, html: str) -> List[Dict]:
        results = []
        soup = BeautifulSoup(html, 'html.parser')
        
        try:
            tables = soup.find_all('table')
            for table in tables:
                rows = table.find_all('tr')
                for row in rows:
                    cols = row.find_all('td')
                    if len(cols) >= 8:
                        try:
                            draw_number = cols[0].get_text().strip()
                            draw_date = cols[1].get_text().strip()
                            
                            reds = []
                            for i in range(2, 8):
                                red_text = cols[i].get_text().strip()
                                if red_text.isdigit():
                                    reds.append(int(red_text))
                            
                            blue_text = cols[8].get_text().strip() if len(cols) > 8 else ''
                            blue = int(blue_text) if blue_text.isdigit() else None
                            
                            if len(reds) == 6 and blue and draw_number:
                                results.append({
                                    'draw_number': draw_number,
                                    'draw_date': draw_date,
                                    'reds': sorted(reds),
                                    'blue': blue
                                })
                        except Exception as e:
                            continue
        except Exception as e:
            print(f"解析历史开奖数据失败: {e}")
        
        return results

    def get_latest_draw(self) -> Optional[Dict]:
        html = self.fetch_page(self.base_url)
        if html:
            return self.parse_latest_draw(html)
        return None

    def get_history_draws(self, pages: int = 3) -> List[Dict]:
        all_draws = []
        
        for page in range(1, pages + 1):
            url = f"{self.base_url}index_{page}.shtml" if page > 1 else self.base_url
            html = self.fetch_page(url)
            if html:
                draws = self.parse_history_draws(html)
                all_draws.extend(draws)
        
        return all_draws
