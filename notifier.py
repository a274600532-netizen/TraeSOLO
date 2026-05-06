import requests
import json
from typing import List, Tuple, Optional, Dict
from datetime import datetime


class FeishuNotifier:
    def __init__(self, webhook_url: Optional[str] = None):
        self.webhook_url = webhook_url

    def set_webhook(self, webhook_url: str):
        self.webhook_url = webhook_url

    def send_message(self, content: str, title: Optional[str] = None) -> bool:
        if not self.webhook_url:
            print("未配置飞书webhook，跳过消息推送")
            return False
        
        try:
            message = {
                "msg_type": "interactive",
                "card": {
                    "config": {
                        "wide_screen_mode": True
                    },
                    "elements": [
                        {
                            "tag": "div",
                            "text": {
                                "tag": "lark_md",
                                "content": content
                            }
                        }
                    ]
                }
            }
            
            if title:
                message["card"]["header"] = {
                    "title": {
                        "tag": "plain_text",
                        "content": title
                    }
                }
            
            response = requests.post(
                self.webhook_url,
                data=json.dumps(message),
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            
            if response.status_code == 200:
                print("飞书消息推送成功")
                return True
            else:
                print(f"飞书消息推送失败: {response.text}")
                return False
                
        except Exception as e:
            print(f"飞书消息推送异常: {e}")
            return False

    def send_draw_notification(self, draw: Dict, predictions: Optional[List[Dict]] = None) -> bool:
        red_str = " ".join([f"{r:02d}" for r in draw['reds']])
        blue_str = f"{draw['blue']:02d}"
        
        content = f"**🎲 双色球第 {draw['draw_number']} 期开奖结果**\n\n"
        content += f"📅 开奖日期：{draw['draw_date']}\n\n"
        content += f"🔴 红球：{red_str}\n\n"
        content += f"🔵 蓝球：{blue_str}\n\n"
        
        if predictions:
            content += "---\n\n"
            content += "**🎯 预测对比分析**\n\n"
            
            for pred in predictions:
                pred_reds = pred['reds']
                pred_blue = pred['blue']
                match_red = len(set(draw['reds']) & set(pred_reds))
                match_blue = 1 if draw['blue'] == pred_blue else 0
                
                pred_red_str = " ".join([f"{r:02d}" for r in pred_reds])
                content += f"📝 第{pred['note_index']}注：{pred_red_str} + {pred_blue:02d}\n"
                content += f"   中{match_red}红 + {match_blue}蓝\n\n"
        
        return self.send_message(content, title="双色球开奖通知")

    def send_prediction_notification(self, notes: List[Tuple[List[int], int]], 
                                     red_covered: int, analysis: Dict) -> bool:
        content = f"**🤖 双色球预测推荐**\n\n"
        content += f"📅 预测日期：{datetime.now().strftime('%Y-%m-%d')}\n\n"
        content += f"📊 红球覆盖：{red_covered}个号码\n\n"
        
        hot_reds = analysis.get('red', {}).get('hot', [])
        cold_reds = analysis.get('red', {}).get('cold', [])
        hot_blues = analysis.get('blue', {}).get('hot', [])
        missing_blues = analysis.get('blue', {}).get('missing', [])
        
        if hot_reds:
            hot_str = " ".join([f"{x:02d}" for x in hot_reds[:8]])
            content += f"🔥 热门红球：{hot_str}\n"
        
        if cold_reds:
            cold_str = " ".join([f"{x:02d}" for x in cold_reds[:8]])
            content += f"❄️ 冷门红球：{cold_str}\n"
        
        if hot_blues:
            hot_blue_str = " ".join([f"{x:02d}" for x in hot_blues])
            content += f"🔥 热门蓝球：{hot_blue_str}\n"
        
        if missing_blues:
            missing_list = [x[0] for x in missing_blues[:5]]
            missing_str = " ".join([f"{x:02d}" for x in missing_list])
            content += f"⏰ 遗漏蓝球：{missing_str}\n\n"
        
        content += "---\n\n"
        content += "**🎱 推荐号码**\n\n"
        
        for idx, (reds, blue) in enumerate(notes, 1):
            red_str = " ".join([f"{x:02d}" for x in reds])
            content += f"📌 第{idx}注：{red_str} + {blue:02d}\n\n"
        
        content += "⚠️ 以上预测仅供参考，请理性购彩！"
        
        return self.send_message(content, title="双色球预测推荐")
