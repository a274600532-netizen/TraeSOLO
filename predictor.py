import random
from typing import List, Tuple, Set
from datetime import datetime
from database import SSQDatabase
from analyzer import SSQAnalyzer


class EnhancedSSQPredictor:
    def __init__(self, db: SSQDatabase):
        self.db = db
        self.analyzer = SSQAnalyzer(db)

    def generate_red_note_with_analysis(self, hot_reds: List[int], warm_reds: List[int], 
                                       cold_reds: List[int], recent_trend: List[int],
                                       zone_patterns: dict, cold_required: int = 1,
                                       use_recent: bool = False) -> List[int]:
        structures = list(zone_patterns.keys()) if zone_patterns else ['2-2-2', '3-2-1', '4-1-1']
        
        for _ in range(2000):
            structure = random.choices(
                structures,
                weights=[zone_patterns.get(s, 1) for s in structures]
            )[0] if zone_patterns else random.choice(structures)
            
            nums = self.generate_by_zone_structure(structure, hot_reds, warm_reds, cold_reds, cold_required)
            
            if nums and len(set(nums)) == 6:
                nums = sorted(list(set(nums)))
                if self.check_sum(nums) and self.check_consecutive(nums):
                    if use_recent and recent_trend:
                        if not set(nums) & set(recent_trend):
                            continue
                    return nums
        
        return self.fallback_generate(hot_reds, warm_reds, cold_reds, cold_required)

    def generate_by_zone_structure(self, structure: str, hot_reds: List[int], 
                                   warm_reds: List[int], cold_reds: List[int],
                                   cold_required: int) -> List[int]:
        zone_counts = list(map(int, structure.split('-')))
        
        zone1 = []
        zone2 = []
        zone3 = []
        
        zone1_candidates = self.filter_by_zone(hot_reds + warm_reds + cold_reds, 1)
        zone2_candidates = self.filter_by_zone(hot_reds + warm_reds + cold_reds, 2)
        zone3_candidates = self.filter_by_zone(hot_reds + warm_reds + cold_reds, 3)
        
        if len(zone1_candidates) >= zone_counts[0]:
            zone1 = random.sample(zone1_candidates, zone_counts[0])
        else:
            zone1 = zone1_candidates
            remaining = zone_counts[0] - len(zone1)
            zone1.extend(random.sample([x for x in range(1, 12) if x not in zone1], remaining))
        
        if len(zone2_candidates) >= zone_counts[1]:
            zone2 = random.sample(zone2_candidates, zone_counts[1])
        else:
            zone2 = zone2_candidates
            remaining = zone_counts[1] - len(zone2)
            zone2.extend(random.sample([x for x in range(12, 23) if x not in zone2], remaining))
        
        if len(zone3_candidates) >= zone_counts[2]:
            zone3 = random.sample(zone3_candidates, zone_counts[2])
        else:
            zone3 = zone3_candidates
            remaining = zone_counts[2] - len(zone3)
            zone3.extend(random.sample([x for x in range(23, 34) if x not in zone3], remaining))
        
        nums = zone1 + zone2 + zone3
        
        cold_in = len([n for n in nums if n in cold_reds])
        if cold_in < cold_required:
            needed = cold_required - cold_in
            for i in range(needed):
                if cold_reds:
                    cold_candidate = random.choice(cold_reds)
                    if cold_candidate not in nums:
                        for idx in range(len(nums)):
                            if nums[idx] not in cold_reds:
                                nums[idx] = cold_candidate
                                break
        
        hot_in = len([n for n in nums if n in hot_reds])
        if hot_in < 2 or hot_in > 3:
            if hot_in < 2:
                needed = 2 - hot_in
                for i in range(needed):
                    if hot_reds:
                        hot_candidate = random.choice(hot_reds)
                        if hot_candidate not in nums:
                            for idx in range(len(nums)):
                                if nums[idx] not in hot_reds:
                                    nums[idx] = hot_candidate
                                    break
        
        return nums

    def fallback_generate(self, hot_reds: List[int], warm_reds: List[int], 
                         cold_reds: List[int], cold_required: int) -> List[int]:
        nums = []
        
        hot_count = random.randint(2, 3)
        cold_count = max(cold_required, 1)
        warm_count = 6 - hot_count - cold_count
        
        if hot_reds:
            nums.extend(random.sample(hot_reds, min(hot_count, len(hot_reds))))
        if warm_reds:
            nums.extend(random.sample(warm_reds, min(warm_count, len(warm_reds))))
        if cold_reds:
            nums.extend(random.sample(cold_reds, min(cold_count, len(cold_reds))))
        
        while len(nums) < 6:
            num = random.randint(1, 33)
            if num not in nums:
                nums.append(num)
        
        return sorted(list(set(nums)))

    def filter_by_zone(self, candidates: List[int], zone: int) -> List[int]:
        if zone == 1:
            return [x for x in candidates if 1 <= x <= 11]
        elif zone == 2:
            return [x for x in candidates if 12 <= x <= 22]
        else:
            return [x for x in candidates if 23 <= x <= 33]

    def check_sum(self, nums: List[int]) -> bool:
        return 85 <= sum(nums) <= 140

    def check_consecutive(self, nums: List[int]) -> bool:
        sorted_nums = sorted(nums)
        for i in range(len(sorted_nums) - 1):
            if sorted_nums[i + 1] - sorted_nums[i] <= 2:
                return True
        return False

    def check_overlap(self, new_nums: List[int], existing_notes: List[List[int]]) -> bool:
        for note in existing_notes:
            overlap = len(set(new_nums) & set(note))
            if overlap > 2:
                return False
        return True

    def generate_blue_note(self, hot_blues: List[int], cold_blues: List[int], 
                          missing_blues: List[tuple], used_blues: Set[int]) -> int:
        available = [b for b in range(1, 17) if b not in used_blues]
        
        candidates = []
        for b in hot_blues:
            if b in available and b not in candidates:
                candidates.append(b)
        
        for b, _ in missing_blues:
            if b in available and b not in candidates:
                candidates.append(b)
        
        for b in cold_blues:
            if b in available and b not in candidates:
                candidates.append(b)
        
        if candidates:
            weights = []
            for b in candidates:
                if b in hot_blues:
                    weights.append(3)
                elif b in dict(missing_blues):
                    weights.append(4)
                else:
                    weights.append(1)
            return random.choices(candidates, weights=weights)[0]
        
        return random.choice(available)

    def generate_5_notes(self) -> Tuple[List[Tuple[List[int], int]], int]:
        summary = self.analyzer.get_summary()
        
        hot_reds = summary.get('red', {}).get('hot', [])
        warm_reds = summary.get('red', {}).get('warm', [])
        cold_reds = summary.get('red', {}).get('cold', [])
        hot_blues = summary.get('blue', {}).get('hot', [])
        cold_blues = summary.get('blue', {}).get('cold', [])
        missing_blues = summary.get('blue', {}).get('missing', [])
        recent_trend = summary.get('recent_trend', [])
        zone_patterns = summary.get('zone_patterns', {})
        
        if not hot_reds:
            hot_reds = random.sample(range(1, 34), 12)
        if not warm_reds:
            warm_reds = random.sample([x for x in range(1, 34) if x not in hot_reds], 9)
        if not cold_reds:
            cold_reds = [x for x in range(1, 34) if x not in hot_reds and x not in warm_reds]
        
        notes = []
        used_blues = set()
        all_reds = set()
        used_recent_count = 0
        extra_cold_count = 0
        
        for _ in range(50000):
            if len(notes) == 5:
                break
            
            cold_required = 1
            use_recent = False
            
            if used_recent_count < 2:
                use_recent = True
            if extra_cold_count < 1 and len(notes) >= 1:
                cold_required = 2
            
            reds = self.generate_red_note_with_analysis(
                hot_reds, warm_reds, cold_reds, recent_trend, 
                zone_patterns, cold_required, use_recent
            )
            
            if not reds or not self.check_overlap(reds, [n[0] for n in notes]):
                continue
            
            blue = self.generate_blue_note(hot_blues, cold_blues, missing_blues, used_blues)
            
            notes.append((reds, blue))
            used_blues.add(blue)
            all_reds.update(reds)
            
            if use_recent and set(reds) & set(recent_trend):
                used_recent_count += 1
            if cold_required == 2:
                extra_cold_count += 1
        
        if len(all_reds) < 20:
            return self.generate_5_notes()
        
        return notes, len(all_reds)

    def save_predictions(self, notes: List[Tuple[List[int], int]]):
        predict_date = datetime.now().strftime('%Y-%m-%d')
        for idx, (reds, blue) in enumerate(notes, 1):
            self.db.insert_prediction(predict_date, reds, blue, idx)
