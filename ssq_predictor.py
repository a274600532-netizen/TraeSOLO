import random
from typing import List, Tuple, Set
from collections import Counter


class SSQGenerator:
    def __init__(self):
        self.red_balls = list(range(1, 34))
        self.blue_balls = list(range(1, 17))
        self.hot_ratio = 0.35
        self.warm_ratio = 0.35
        self.cold_ratio = 0.30
        self.recent_numbers = set()
        self.hot_blue = []
        self.overdue_blue = []

    def generate_temperature_groups(self):
        random.shuffle(self.red_balls)
        hot_count = int(len(self.red_balls) * self.hot_ratio)
        warm_count = int(len(self.red_balls) * self.warm_ratio)
        hot = self.red_balls[:hot_count]
        warm = self.red_balls[hot_count:hot_count + warm_count]
        cold = self.red_balls[hot_count + warm_count:]
        return hot, warm, cold

    def generate_interval_distribution(self, structure):
        intervals = [[], [], []]
        if structure == '2-2-2':
            intervals[0] = random.sample(range(1, 12), 2)
            intervals[1] = random.sample(range(12, 23), 2)
            intervals[2] = random.sample(range(23, 34), 2)
        elif structure == '3-2-1':
            intervals[0] = random.sample(range(1, 12), 3)
            intervals[1] = random.sample(range(12, 23), 2)
            intervals[2] = random.sample(range(23, 34), 1)
        elif structure == '4-1-1':
            intervals[0] = random.sample(range(1, 12), 4)
            intervals[1] = random.sample(range(12, 23), 1)
            intervals[2] = random.sample(range(23, 34), 1)
        return [num for interval in intervals for num in interval]

    def check_consecutive(self, nums):
        sorted_nums = sorted(nums)
        consecutive_count = 0
        for i in range(len(sorted_nums) - 1):
            if sorted_nums[i + 1] - sorted_nums[i] <= 2:
                consecutive_count += 1
        return consecutive_count >= 1

    def check_sum(self, nums):
        return 85 <= sum(nums) <= 140

    def check_temperature(self, nums, hot, warm, cold, cold_required=1):
        hot_in = len([n for n in nums if n in hot])
        warm_in = len([n for n in nums if n in warm])
        cold_in = len([n for n in nums if n in cold])
        return 2 <= hot_in <= 3 and 2 <= warm_in <= 3 and cold_in >= cold_required

    def check_overlap(self, new_nums, existing_notes):
        for note in existing_notes:
            overlap = len(set(new_nums) & set(note[0]))
            if overlap > 2:
                return False
        return True

    def generate_red_note(self, hot, warm, cold, cold_required=1, use_recent=False):
        structures = ['2-2-2', '3-2-1', '4-1-1']
        for _ in range(1000):
            structure = random.choice(structures)
            nums = self.generate_interval_distribution(structure)
            if (self.check_sum(nums) and 
                self.check_consecutive(nums) and 
                self.check_temperature(nums, hot, warm, cold, cold_required)):
                if use_recent and self.recent_numbers:
                    if not (set(nums) & self.recent_numbers):
                        continue
                return sorted(nums)
        return None

    def generate_blue_note(self, used_blue):
        available = [b for b in self.blue_balls if b not in used_blue]
        candidates = []
        if self.hot_blue:
            candidates.extend([b for b in self.hot_blue if b in available])
        if self.overdue_blue:
            candidates.extend([b for b in self.overdue_blue if b in available and b not in candidates])
        if candidates:
            return random.choice(candidates)
        return random.choice(available)

    def generate_5_notes(self):
        hot, warm, cold = self.generate_temperature_groups()
        self.recent_numbers = set(random.sample(self.red_balls, random.randint(5, 10)))
        self.hot_blue = random.sample(self.blue_balls, 5)
        self.overdue_blue = random.sample([b for b in self.blue_balls if b not in self.hot_blue], 5)

        notes = []
        used_blue = set()
        used_recent_count = 0
        extra_cold_count = 0

        for attempt in range(10000):
            cold_req = 1
            use_recent = False

            if used_recent_count < 2:
                use_recent = True
            if extra_cold_count < 1 and len(notes) >= 1:
                cold_req = 2

            red = self.generate_red_note(hot, warm, cold, cold_req, use_recent)
            if not red:
                continue
            if not self.check_overlap(red, notes):
                continue

            blue = self.generate_blue_note(used_blue)
            notes.append((red, blue))
            used_blue.add(blue)

            if use_recent and set(red) & self.recent_numbers:
                used_recent_count += 1
            if cold_req == 2:
                extra_cold_count += 1

            if len(notes) == 5:
                break

        all_red = set()
        for note in notes:
            all_red.update(note[0])

        if len(all_red) < 20:
            return self.generate_5_notes()

        return notes, len(all_red)


def main():
    generator = SSQGenerator()
    notes, total_covered = generator.generate_5_notes()

    print("=" * 50)
    print("双色球预测号码")
    print("=" * 50)
    print(f"红球覆盖数: {total_covered}个")
    print("-" * 50)

    for i, (red, blue) in enumerate(notes, 1):
        red_str = " ".join([f"{n:02d}" for n in red])
        blue_str = f"{blue:02d}"
        print(f"第{i}注: 红球 {red_str} + 蓝球 {blue_str}")

    print("-" * 50)


if __name__ == "__main__":
    main()
