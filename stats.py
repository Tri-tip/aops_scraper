import json


class Stats:
    def __init__(self, num : int):
        self.num = num

        stats = open(f"stats/stats{str(self.num)}.json", "r")
        self.stats_data = json.load(stats)
        stats.close()

    def add_exam(self, exam : str, year : int):
        if [exam, year] in self.stats_data["tests-completed"]:
            raise ValueError("This test has already been scraped!")
        self.stats_data["tests-completed"].append([exam, year])

    def add_success_problem(self):
        self.stats_data["total-problems"] += 1
        self.stats_data["parsed-problems"] += 1

    def add_geo_problem(self):
        self.stats_data["total-problems"] += 1
        self.stats_data["diagram-problems"] += 1

    def add_err_problem(self):
        self.stats_data["total-problems"] += 1
        self.stats_data["errored-problems"] += 1

    def add_unboxed_problem(self):
        self.stats_data["total-problems"] += 1
        self.stats_data["unboxed-problems"] += 1

    def stats_upload(self):
        with open(f"stats/stats{str(self.num)}.json", "w") as stats:
            json.dump(self.stats_data, stats)
        stats.close()

    def stats_clear(self):
        self.stats_data["total-problems"] = 0
        self.stats_data["errored-problems"] = 0
        self.stats_data["unboxed-problems"] = 0
        self.stats_data["diagram-problems"] = 0
        self.stats_data["parsed-problems"] = 0
        self.stats_data["tests-completed"] = []

stats_dict = {
    1: Stats(1),
    2: Stats(2),
    3: Stats(3),
    4: Stats(4),
    5: Stats(5),
    6: Stats(6),
}