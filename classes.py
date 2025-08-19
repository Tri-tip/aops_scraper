# represents a combination of AOPS header and content for parsing
from collections import namedtuple

class Combo:
    def __init__(self, head, content):
        self.head = head
        self.content = content

class ProblemData:
    def __init__(self, year : int, exam : str, num : int):
       self.year = year
       self.exam = exam
       self.num = num
    
    def file_name(self):
        pass

class Problem:
    def __init__(self, exam, year, num, problem, solution, answer):
        self.exam = exam
        self.year = year
        self.num = num
        self.problem = problem 
        self.solution = solution
        self.answer = answer
    def to_JSON(self):
        return {
            "exam": self.exam,
            "year": self.year,
            "prob_num": self.num,
            "difficulty": self.get_difficulty(),
            "problem": self.problem,
            "solution": self.solution,
            "answer": self.answer
        }
        return f'{{\n    "exam": "{self.exam}", "year": "{self.year}", "problem_num": "{self.num}",\n    "problem": "{self.problem}",\n    "solution": "{self.solution}",\n    "answer": "{self.answer}",\n    "difficulty": "{self.get_difficulty()}"\n}}'
    def get_difficulty(self):
        return difficulty(self.exam, self.num)
    
exams = [
    "AMC_8",  # 1999 and later
    "AMC_10A",  # 2002 and later
    "AMC_10B",  # 2002 and later
    "AMC_12A",  # 2002 and later
    "AMC_12B",  # 2002 and later
    "AIME_I",  # 2000 and later
    "AIME_II", # 2000 and later
    "USAMO", # 1972 and later
    "AHSME", # 1950 to 1999
    ]  

def isMCExam(exam : str, year : int, num : int):
    assert exam in exams
    return True

def getMCtype(exam : str, year : int, num : int):
    return "boxed"

def difficulty(exam : str, problem : int) -> int:
    if exam not in exams:
        raise ValueError("Invalid exam passed to difficulty evaluation!")
    match exam:
        case "AMC_8":
            if problem >= 1 and problem <= 12:
                src_range, score = [1, 12], [1, 1.25]
            elif problem >= 13 and problem <= 25:
                src_range, score = [13, 25], [1.5, 2]
            else:
                raise ValueError("Invalid problem!")
        case "AMC_10A" | "AMC_10B":
            if problem >= 1 and problem <= 10:
                src_range, score = [1, 10], [1, 2]
            elif problem >= 11 and problem <= 20:
                src_range, score = [11, 20], [2, 3]
            elif problem >= 21 and problem <= 25:
                src_range, score = [21, 25], [3.5, 4.5]
            else:
                raise ValueError("Invalid problem!")
        case "AMC_12A" | "AMC_12B":
            if problem >= 1 and problem <= 10:
                src_range, score = [1, 10], [1.5, 2]
            elif problem >= 11 and problem <= 20:
                src_range, score = [11, 20], [2.5, 3.5]
            elif problem >= 21 and problem <= 25:
                src_range, score = [21, 25], [4, 5]
            else:
                raise ValueError("Invalid problem!")
        case "AHSME":
            return -1 
            
        case "AIME_I" | "AIME_II":
            if problem >= 1 and problem <= 5:
                src_range, score = [1, 5], [3, 3.5]
            elif problem >= 6 and problem <= 9:
                src_range, score = [6, 9], [4, 4.5]
            elif problem >= 10 and problem <= 12:
                src_range, score = [10, 12], [5, 5.5]
            elif problem >= 13 and problem <= 15:
                src_range, score = [13, 15], [6, 7]
            else:
                raise ValueError("Invalid problem!")
        case "USAMO":
            if problem == 1 or problem == 4:
                return 6.5
            if problem == 2 or problem == 5:
                return 7.5
            if problem == 3 or problem == 6:
                return 8.5
    
    return mapper(src_range, score)(problem)
def mapper(src_range, score):
    def ret(num):
        mapped = ((num - src_range[0]) / (src_range[1] - src_range[0])) * (score[1] - score[0]) + score[0]
        mapped = round(mapped / 0.25) * 0.25
        return mapped
    return ret