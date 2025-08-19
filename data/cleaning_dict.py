unicode_cleaner = {
    # "\u221a": "\\sqrt", 
    # "\u00b0": "degree", 
    # "\u03c0": "\\pi", 
    # "\u201c": "\"", 
    # "\u201d": "\"",
    # "\u03b8": "\\theta",
    # "\u2264": "<=",
    # "\u2018": "\'",
    # "\u2019": "\'",
    # "\u2211": "\\sum",
    # "\u2218": "degree",
    # "\u2014": "--",
    # "\u00b7": "\\cdot",
    # "\u03bc": "\\mu",
    # "\u2026": "...",
    # "\u2022": "-",
    # "\u2013": "-",
    # "\uff1f": "?",
    # "\u00d7": "*",
    "sqrt": "\\sqrt",
}
import re

def clean_text(text : str):
    for key in unicode_cleaner.keys():
        text = text.replace(key, unicode_cleaner[key])
    return text

def clean_dict(dict):
    for key in dict.keys():
        if type(dict[key]) == str:
            # clean sqrt
            text = dict[key]
            # inner_match = re.search(r"sqrt\((\w*)\)", text)
            # if inner_match:
            #     inner_text = inner_match.group(1)
            # else:
            #     continue
            # new_str = f"sqrt{{{inner_text}}}"
            # text = text.replace(f"sqrt({inner_text})", new_str)
            # dict[key] = text

            # replace sqrt with \\sqrt if 
            new_text = re.sub(r"(?<!\\\\)sqrt", "\\\\sqrt", text)
            dict[key] = new_text

            # clean text
            # dict[key] = clean_text(dict[key])
    
    return dict

import json
f = open("data/AMC_AHSME.json", "r")
dataset = json.load(f)
f.close()

new_data = []
for data in dataset:
    new_data.append(clean_dict(data))

f = open("data/AMC_AHSME.json", "w")
json.dump(new_data, f)
f.close()

# 711 instances of \\u\w: 
    # 433 instances \\u\d{1,5}: # all digits
        # \u221a: 194
        # \u00b0: 11
        # \u03c0: 52

    # 278 instances \\u[a-z] # all text
        # 187 instances \\underline
        # 62 instances \\uparrow
        # 21 instances \\underbrace
        # 4 instances \\underset
        # 1 instance \\uff1f
        # 3 instances \\usepackage
