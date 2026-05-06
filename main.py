import time
import schedule
from datetime import datetime
import os
from database import SSQDatabase
from crawler import SSQCrawler
from analyzer import SSQAnalyzer
from predictor import EnhancedSSQPredictor
from notifier import FeishuNotifier


class SSQManager:
    def __init__(self, feishu_webhook: str = None):
        self.db = SSQDatabase()
        self.crawler = SSQCrawler()
        self.analyzer = SSQAnalyzer(self.db)
        self.predictor = EnhancedSSQPredictor(self.db)
        self.notifier = FeishuNotifier(feishu_webhook)
        self.last_processed_draw = None

    def fetch_and_save_latest_draw(self) -> bool:
        try:
            draw = self.crawler.get_latest_draw()
            if draw:
                if draw['draw_number'] != self.last_processed_draw:
                    self.db.insert_draw(
                        draw['draw_date'],
                        draw['draw_number'],
                        draw['reds'],
                        draw['blue']
                    )
                    self.last_processed_draw = draw['draw_number']
                    print(f"成功获取并保存第 {draw['draw_number']} 期开奖数据")
                    return True, draw
                else:
                    print("数据已存在，无需更新")
                    return False, draw
            return False, None
        except Exception as e:
            print(f"获取开奖数据失败: {e}")
            return False, None

    def fetch_and_save_history(self, pages: int = 5):
        try:
            draws = self.crawler.get_history_draws(pages)
            for draw in draws:
                self.db.insert_draw(
                    draw['draw_date'],
                    draw['draw_number'],
                    draw['reds'],
                    draw['blue']
                )
            print(f"成功获取并保存 {len(draws)} 期历史开奖数据")
        except Exception as e:
            print(f"获取历史开奖数据失败: {e}")

    def generate_and_save_predictions(self) -> tuple:
        try:
            notes, red_covered = self.predictor.generate_5_notes()
            self.predictor.save_predictions(notes)
            
            print("=" * 60)
            print("双色球预测号码")
            print("=" * 60)
            print(f"红球覆盖：{red_covered}个")
            print("-" * 60)
            
            for idx, (reds, blue) in enumerate(notes, 1):
                red_str = " ".join([f"{x:02d}" for x in reds])
                print(f"第{idx}注：{red_str} + {blue:02d}")
            
            print("-" * 60)
            return notes, red_covered
        except Exception as e:
            print(f"生成预测号码失败: {e}")
            return [], 0

    def analyze_predictions(self, draw: dict):
        try:
            unanalyzed = self.db.get_unanalyzed_predictions()
            
            if unanalyzed:
                print(f"分析 {len(unanalyzed)} 个预测结果")
                predictions_to_compare = []
                
                for pred in unanalyzed:
                    match_red = len(set(draw['reds']) & set(pred['reds']))
                    match_blue = 1 if draw['blue'] == pred['blue'] else 0
                    
                    self.db.update_prediction_analysis(
                        pred['id'],
                        draw['draw_number'],
                        match_red,
                        match_blue
                    )
                    
                    predictions_to_compare.append({
                        'reds': pred['reds'],
                        'blue': pred['blue'],
                        'note_index': pred['note_index']
                    })
                
                return predictions_to_compare
            return []
        except Exception as e:
            print(f"分析预测结果失败: {e}")
            return []

    def run_draw_day_job(self):
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 开始执行开奖日任务...")
        
        success, draw = self.fetch_and_save_latest_draw()
        
        if draw:
            self.analyzer = SSQAnalyzer(self.db)
            self.predictor.analyzer = self.analyzer
            
            predictions = self.analyze_predictions(draw)
            
            analysis = self.analyzer.get_summary()
            notes, red_covered = self.generate_and_save_predictions()
            
            self.notifier.send_draw_notification(draw, predictions)
            
            if notes:
                self.notifier.send_prediction_notification(notes, red_covered, analysis)
        
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 开奖日任务完成")

    def run_non_draw_day_job(self):
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 开始执行非开奖日任务...")
        
        self.fetch_and_save_latest_draw()
        
        self.analyzer = SSQAnalyzer(self.db)
        self.predictor.analyzer = self.analyzer
        
        analysis = self.analyzer.get_summary()
        notes, red_covered = self.generate_and_save_predictions()
        
        if notes:
            self.notifier.send_prediction_notification(notes, red_covered, analysis)
        
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 非开奖日任务完成")

    def manual_run(self):
        print("手动运行模式")
        self.fetch_and_save_history(3)
        self.run_non_draw_day_job()


def main():
    import sys
    
    webhook = os.environ.get('FEISHU_WEBHOOK', '')
    manager = SSQManager(webhook)
    
    if len(sys.argv) > 1 and sys.argv[1] == '--manual':
        manager.manual_run()
    else:
        schedule.every().monday.at("21:30").do(manager.run_draw_day_job)
        schedule.every().wednesday.at("21:30").do(manager.run_draw_day_job)
        schedule.every().friday.at("21:30").do(manager.run_draw_day_job)
        
        schedule.every().tuesday.at("10:00").do(manager.run_non_draw_day_job)
        schedule.every().thursday.at("10:00").do(manager.run_non_draw_day_job)
        schedule.every().saturday.at("10:00").do(manager.run_non_draw_day_job)
        schedule.every().sunday.at("10:00").do(manager.run_non_draw_day_job)
        
        print("双色球预测系统已启动，定时任务已设置")
        print("开奖日（一、三、五）21:30执行开奖通知")
        print("每日10:00执行预测推荐")
        print("使用 --manual 参数可手动运行一次")
        
        while True:
            schedule.run_pending()
            time.sleep(60)


if __name__ == "__main__":
    main()
