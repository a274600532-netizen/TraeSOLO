from typing import List, Dict, Tuple
from collections import Counter
from database import SSQDatabase


class SSQAnalyzer:
    def __init__(self, db: SSQDatabase):
        self.db = db
        self.draws = db.get_all_draws()

    def analyze_red_balls(self, recent_count: int = 50) -> Dict:
        if not self.draws:
            return {}
        
        recent_draws = self.draws[:recent_count]
        
        red_counter = Counter()
        red_missing = {i: 0 for i in range(1, 34)}
        
        for i, draw in enumerate(recent_draws):
            reds = draw['reds']
            for r in reds:
                red_counter[r] += 1
            for num in range(1, 34):
                if num not in reds and red_missing[num] == 0:
                    red_missing[num] = i
        
        sorted_reds = sorted(red_counter.items(), key=lambda x: x[1], reverse=True)
        hot_reds = [x[0] for x in sorted_reds[:12]]
        cold_reds = [x[0] for x in sorted_reds[-12:]]
        warm_reds = [x[0] for x in sorted_reds[12:-12]]
        
        sorted_missing = sorted(red_missing.items(), key=lambda x: x[1], reverse=True)
        
        return {
            'hot': hot_reds,
            'warm': warm_reds,
            'cold': cold_reds,
            'missing': sorted_missing,
            'counts': red_counter
        }

    def analyze_blue_balls(self, recent_count: int = 50) -> Dict:
        if not self.draws:
            return {}
        
        recent_draws = self.draws[:recent_count]
        
        blue_counter = Counter()
        blue_missing = {i: 0 for i in range(1, 17)}
        
        for i, draw in enumerate(recent_draws):
            blue = draw['blue']
            blue_counter[blue] += 1
            for num in range(1, 17):
                if num != blue and blue_missing[num] == 0:
                    blue_missing[num] = i
        
        sorted_blues = sorted(blue_counter.items(), key=lambda x: x[1], reverse=True)
        hot_blues = [x[0] for x in sorted_blues[:6]]
        cold_blues = [x[0] for x in sorted_blues[-6:]]
        
        sorted_missing = sorted(blue_missing.items(), key=lambda x: x[1], reverse=True)
        
        return {
            'hot': hot_blues,
            'cold': cold_blues,
            'missing': sorted_missing,
            'counts': blue_counter
        }

    def get_recent_trend(self, count: int = 3) -> List[int]:
        if not self.draws:
            return []
        
        recent_reds = set()
        for draw in self.draws[:count]:
            recent_reds.update(draw['reds'])
        
        return list(recent_reds)

    def get_zone_distribution(self, num: int) -> int:
        if 1 <= num <= 11:
            return 1
        elif 12 <= num <= 22:
            return 2
        else:
            return 3

    def analyze_zone_patterns(self, recent_count: int = 30) -> Counter:
        if not self.draws:
            return Counter()
        
        patterns = []
        for draw in self.draws[:recent_count]:
            zone1, zone2, zone3 = 0, 0, 0
            for red in draw['reds']:
                zone = self.get_zone_distribution(red)
                if zone == 1:
                    zone1 += 1
                elif zone == 2:
                    zone2 += 1
                else:
                    zone3 += 1
            pattern = f"{zone1}-{zone2}-{zone3}"
            patterns.append(pattern)
        
        return Counter(patterns)

    def analyze_consecutive_numbers(self, recent_count: int = 50) -> Dict:
        if not self.draws:
            return {'has_consecutive': 0, 'no_consecutive': 0}
        
        result = {'has_consecutive': 0, 'no_consecutive': 0}
        
        for draw in self.draws[:recent_count]:
            reds = sorted(draw['reds'])
            has_consec = False
            for i in range(len(reds) - 1):
                if reds[i + 1] - reds[i] <= 2:
                    has_consec = True
                    break
            if has_consec:
                result['has_consecutive'] += 1
            else:
                result['no_consecutive'] += 1
        
        return result

    def get_summary(self) -> Dict:
        red_analysis = self.analyze_red_balls()
        blue_analysis = self.analyze_blue_balls()
        recent_trend = self.get_recent_trend()
        zone_patterns = self.analyze_zone_patterns()
        consecutive_analysis = self.analyze_consecutive_numbers()
        
        return {
            'red': red_analysis,
            'blue': blue_analysis,
            'recent_trend': recent_trend,
            'zone_patterns': zone_patterns,
            'consecutive': consecutive_analysis,
            'total_draws': len(self.draws)
        }
