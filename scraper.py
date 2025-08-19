from bs4 import BeautifulSoup
from requests_html import HTMLSession
import re
from classes import *
from pylatexenc.latex2text import LatexNodes2Text
from log import *
from stats import *

session = HTMLSession() 
latex_parser = LatexNodes2Text()

# function to format a RawGen into a request to AOPS
def url_gen(year : int, exam : str, num : int):
    if exam not in exams:
        raise ValueError("Invalid exam")
    # will handle other checks by just seeing if the page exists or not 
    url = f"https://artofproblemsolving.com/wiki/index.php?title={year}_{exam}_Problems/Problem_{num}&action=edit"
    return url
    
def filename_gen(folder, year : int, exam : str, num : int):
    return f"data/{folder}/{exam}_{year}_p{num}.json"

# function to generate raw text based on the problem parameters 
def raw_text(url):
    try:
        res = session.get(url)
    except Exception:
        raise ValueError("An error occured when fetching data for the URL:\n", url)
    
    # decode binary to utf-8, then immediately escape escapes to prevent corruption
    page_text = res.html.raw_html.decode().replace("\\", "\\\\")

    soup = BeautifulSoup(page_text, "html.parser")
    soup_text = soup.get_text()

    # rudimentary check that the problem and page etc do exist 
    check_txt = "You do not have permission to create this page"
    if check_txt in soup_text:
        raise ValueError("This problem does not exist.")
    
    text_area = soup.textarea.contents[0].text

    # redirect handling
    if re.search(r"(?i)#REDIRECT\s*\[\[", text_area):
        raw_prob = re.search(r"(?i)#REDIRECT\s*\[\[(.*)]]", text_area).group(1).replace(" ", "_")
        url = f"https://artofproblemsolving.com/wiki/index.php?title={raw_prob}&action=edit"
        return raw_text(url)
    
    return text_area
    


# product a Combo(head, content) for every header in text
def combinate(text : str):
    # all matches for headers
    all_match = list(re.finditer(r"(?<!\=)==(?!=)[ ]*([\S ]*)[ ]*(?<!\=)==(?!=)", text))

    if not all_match:
        raise ValueError("Problem source did not conform to header-content standards.")

    all_head = [match.group(1) for match in all_match]
    raw_content = re.split(r"(?<!\=)==(?!=)[ ]*[\S ]*[ ]*(?<!\=)==(?!=)", text)

    if all([txt.isspace() for txt in raw_content]):
        raise ValueError("Problem page has no content.")
      
    # replace escaped characters with latex originals
    all_content = []
    for content in raw_content[1:]:
        content = content.replace("<math>", "$").replace("</math>", "$").replace("<cmath>", "$$").replace("</cmath>", "$$")
        all_content.append(content)

    # present in the form of Combos
    all_combos = [Combo(head, content) for head, content in zip(all_head, all_content)]

    return all_combos
    
# parse a list of combinations from problem into question, solution, answer
def parse(combos : list[Combo], exam : str, year : int, num : int):
    raw_problem = [combo for combo in combos if "problem" in combo.head.lower()][0]
    raw_sols = [combo for combo in combos if "solution" in combo.head.lower()]

    if not raw_problem:
        raise ValueError("No header representing problem!")
    if not raw_sols:
        raise ValueError("No header representing solution!")

    # if it's an MC exam, find the MC option and chop it off 
    if isMCExam(exam, year, int):
        MC_opt = re.search(r"\\\\(mathrm|text\w*)\s*{.*[A-G].*}.*\s*\\\\(mathrm|text\w*)\s*{.*[A-G].*}.*\s*\\\\(mathrm|text\w*)\s*{.*[A-G].*}.*", 
                raw_problem.content)
        if not MC_opt:
            raise ValueError("MC Options were not found; no termination point located. ")
        
        clean_problem = Combo(raw_problem.head, raw_problem.content[:MC_opt.start() - 1])
    else: 
        clean_problem = raw_problem

    # filter out any video, graphic, or otherwise LLM-unreadable solutions; must be text
    # TODO: filter out any files .. somehow
    def text_filter(combo : Combo):
        if "Video" in combo.head or "video" in combo.head or "youtu.be" in combo.content:
            return False
        if "</asy>" in combo.content or "<asy>" in combo.content or ".png" in combo.content or ".jpg" in combo.content or ".jpeg" in combo.content:
            return False
        if re.search(r"<\w*>", combo.content) or re.search(r"<\/\w*>", combo.content):
            return False
        return True
    
    # apply filters
    fil_sol = list(filter(text_filter, raw_sols))
    if not fil_sol:
        raise ValueError("No pure-text solutions for problem!")
    if not text_filter(raw_problem):
        raise ValueError("Problem is not pure-text!")
    
    # another filter for solutions to only allow boxed answer ones
    regex_fil = lambda text: re.search(r"\\\\(fbox|boxed)\s*{(.*)}", text.content) is not None
    fil_sol = list(filter(regex_fil, fil_sol))
    if not fil_sol:
        raise ValueError("No boxed answer was found.")
    
    clean_sol = fil_sol[0]

    # filter out credits at bottom and also get the boxed solution
    box_match = re.search(r"\\\\(fbox|boxed)\s*{(.*)}", clean_sol.content)
    end_idx = box_match.span()[1]
    clean_sol.content = clean_sol.content[:end_idx]    
    
    # just some cleanup; protect quotations and newlines
    problem = clean_problem.content.strip()
    solution = clean_sol.content.strip()

    answer = get_MC_answer(raw_problem.content, solution)
    answer = answer.strip()

    return problem, solution, answer


def get_MC_answer(prob_text : str, sol_text : str):
    letters, options = [], []

    # match the letters; do not assume there being 5 or A-E
    all_matches = list(re.finditer(r"\\\\(mathrm|text\w*)\s*{\s*\(\s*([A-E])\s*\)\s*.*?}", prob_text))
    for match in all_matches:
        try:
            letters.append(match.group(2))
        except Exception as e:
            raise ValueError("No group was found for a multiple choice option; problem skipped")
        
    # find everything between the matches for the letters, aka the options
    all_options = re.split(r"\\\\(mathrm|text\w*)\s*{\s*\(\s*[A-E]\s*\)\s*.*?}", prob_text)
    options = all_options[1:]
    for option in options[:]:
        if re.search(r"^(mathrm|text\w*)", option):
            options.remove(option)

    if len(options) != len(letters):
        raise ValueError("Error in multiple choice representation. CODE 2")

    # find the boxed answer from the solution text 
    # if MC_type == "boxed":
    #     answer_letter = re.search(r"\\\\boxed{.*([A-E]).*}", sol_text).group(1)
    # if MC_type == "fbox":
    #     answer_letter = re.search(r"\\\\fbox\s*{\s*([A-E])\s*}", sol_text).group(1)
    # if not answer_letter or answer_letter.isspace():
    #     raise ValueError("Answer was unsalvageable or not boxed; produced empty result.")

    # extract boxed answer from solution text
    # check \boxed
    answer_letter = re.search(r"\\\\boxed\s*{.*([A-E]).*}", sol_text)
    if answer_letter:
        answer_letter = answer_letter.group(1)
    if not answer_letter or answer_letter.isspace():
        # check \fbox
        answer_letter = re.search(r"\\\\fbox\s*{.*([A-E]).*}", sol_text)
        if answer_letter:
            answer_letter = answer_letter.group(1)
        if not answer_letter or answer_letter.isspace():
            # check manually for whatevers inside boxed or fbox; not a letter so
            in_box = re.search(r"\\\\(fbox|boxed)\s*{(.*)}", sol_text)
            if not in_box:
                raise ValueError("Answer was unsalvageable or not boxed; produced empty result.")
            answer = in_box.group(2)
            answer_letter = False
    
    if answer_letter:
        if answer_letter not in letters:
            raise ValueError("Error in multiple choice representation. CODE 1")
        answer = options[letters.index(answer_letter)]

    try:
        answer = str(latex_parser.latex_to_text(answer.replace("\\\\", "\\")))
    except Exception as e:
        print(e)
        raise ValueError("Error in parsing latex for answer.")

    return answer

# remove whitespaces, things like \\quad, etc
def clean_data(prob : str, sol : str, answer : str):
     # \quad, \qquad may be removed as they are just horizontal spaces
    clean_answer = answer.replace("\\\\quad", "").replace("\\\\qquad", "").replace("\\\\ ", "")

    # clean edges of each one for \n and spaces (can't use strip due to double-escaping, repr and str difference)
    clean_prob, clean_sol, clean_answer = clean_edges(prob), clean_edges(sol), clean_edges(clean_answer)
   
    return clean_prob, clean_sol, clean_answer
    

# helper for cleaning edges
def clean_edges(text : str):
    if text[0] == " ":
        return clean_edges(text[1:])
    if text[:2] == "\\n":
        return clean_edges(text[2:])
    if text[-1] == " ":
        return clean_edges(text[:-1])
    if text[-2:] == "\\n":
        return clean_edges(text[:-2])
    return text            


def write_to_file(exam : str, year : int, num : int):
    url = url_gen(year, exam, num)
    text = raw_text(url)
    combos = combinate(text)
    problem, solution, answer = parse(combos, exam, year, num)
    problem, solution, answer = clean_data(problem, solution, answer)
    problem, solution, answer = problem.replace("\\\\", "\\"), solution.replace("\\\\", "\\"), answer.replace("\\\\", "\\")
    prob = Problem(exam, year, num, problem, solution, answer)
    prob_filename = f"data/{exam}.json"

    try: 
        f = open(prob_filename, "r", encoding="utf-8")
        json_data = json.load(f)
        f.close()
    except:
        f = open(prob_filename, "w", encoding="utf-8")
        json_data = []
        json.dump([], f)
        f.close()


    json_data.append(prob.to_JSON())
    f = open(prob_filename, "w", encoding="utf-8")
    json.dump(json_data, f)
    f.close()