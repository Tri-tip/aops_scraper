import json

def dump_to_file(src, target):
    f = open(src, "r") 
    data = json.load(f)
    f.close()

    f = open(target, "r")
    curr_data = json.load(f)
    f.close()

    curr_data.extend(data)

    f = open(target, "w")
    json.dump(curr_data, f)
    f.close()

dump_to_file("data/AMC_12B.json", "data/AMC_AHSME.json")
dump_to_file("data/AMC_12A.json", "data/AMC_AHSME.json")
dump_to_file("data/AMC_10B.json", "data/AMC_AHSME.json")
dump_to_file("data/AMC_10A.json", "data/AMC_AHSME.json")
dump_to_file("data/AMC_8.json", "data/AMC_AHSME.json")
dump_to_file("data/AHSME.json", "data/AMC_AHSME.json")