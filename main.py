from log import *
from stats import *
from scraper import *

def scrape_exam(thread_num, exam, year):
    stats = stats_dict[thread_num]
    stats.add_exam(exam, year)
    log_new_test(thread_num, exam, year)

    if exam == "AHSME":
        up = 51
    else:
        up = 31
    for probnum in range(1, up):
        try:
            write_to_file(exam, year, probnum)
            log_output(thread_num, probnum, "SUCCESS")
            stats.add_success_problem()
        except Exception as e:
            print(url_gen(year, exam, probnum))
            e = str(e)
            if "pure" in e.lower():
                stats.add_geo_problem()
            elif "boxed" in e.lower():
                stats.add_unboxed_problem()
            elif "problem does not exist" not in e.lower() and "invalid problem" not in e.lower():
                stats.add_err_problem()
            log_output(thread_num, probnum, e)
            print(f"{year}, {exam}, {probnum}: ",  e)


    stats.stats_upload()

def start_thread(thread):
    match thread:
        case 1: 
            for year in range(1999, 2025, 1):
                scrape_exam(1, "AMC_8", year)
        case 2: 
            for year in range(2002, 2025, 1):
                scrape_exam(2, "AMC_10A", year)
        case 3: 
            for year in range(2002, 2025, 1):
                scrape_exam(3, "AMC_10B", year)
        case 4: 
            for year in range(2002, 2025, 1):
                scrape_exam(4, "AMC_12A", year)
        case 5: 
            for year in range(2002, 2025, 1):
                scrape_exam(5, "AMC_12B", year)
        case 6: 
            for year in range(1952, 2000, 1):
                scrape_exam(6, "AHSME", year)

        case "special":
            for year in range(1950, 1952, 1):
                scrape_exam(6, "AHSME", year)