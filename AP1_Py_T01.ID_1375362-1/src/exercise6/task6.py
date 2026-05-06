import json
import glob
import os

def main():
    try:
        json_search()
    except ValueError as exception:
        print(f"{exception} \n")
    except FileNotFoundError as exception:
        print(f"{exception} \n")
        main()

def json_search():

    try:
        json_file = glob.glob('./input.txt')
        # проверка существования файла
        if json_file:
            file_open(json_file[0])
        else:
            # Если файла нет, нужно запросить путь к нему через stdin            
            file_path = input("File not exist! Please input path to file (in format */input.txt)\n")

            # Обрабатываем путь
            if os.path.isfile(file_path):
                file_open(file_path)
            else:
                raise FileNotFoundError("Wrong path to file!")
    except:
        raise ValueError("Incorrect file contents")


def file_open(json_file):

    movies = ""

    with open(json_file, "r", encoding="utf-8") as file:
        movies = json.load(file)

        validate_data(movies)

#Есть ли ошибки в цикле, и правильно ли я проверяю title и year
def validate_data(movies):
    # Проверяем на пустоту файла
    if not movies:
        raise ValueError("Empty file!")
    else:
        if not "list1" in movies and not isinstance(movies["list1", list]) or \
        not "list2" in movies and not isinstance(movies["list2", list]):
            raise ValueError("Incorrect data in the file or list is missing")
        else:
            for movie_list in [movies["list1"], movies["list2"]]:
                for film in movie_list:
                    if not isinstance(film, dict):
                        raise ValueError(f"Element {film} not dictionary")
                    else:
                        if not "title" in film or not isinstance(film["title"], str):
                            raise ValueError("Movie title is missing or movie format is not str")
                        else: 
                            if not "year" in film or not isinstance(film["year"], int):
                                raise ValueError("The year of film production is missing or the submitted format is not an integer")

        merge_file(movies["list1"], movies["list2"])
# # или можно сделать так:
#         result = movies['list1'] + movies['list2']
#         result = sorted(result, key=lambda x: x['year'])
#         print_json(result)


def merge_file(list1, list2):

    result = []

    list1_counter, list2_counter = 0, 0

    while list1_counter < len(list1) or list2_counter < len(list2):
        # Проверяем не закончился ли второй список   
        if list1_counter == len(list1):
            result.append(list2[list2_counter])
            list2_counter += 1
        # Проверяем не закончился ли второй список    
        elif list2_counter == len(list2):
            result.append(list1[list1_counter])
            list1_counter += 1
        else:
            if list1[list1_counter]["year"] <= list2[list2_counter]["year"]:
                result.append(list1[list1_counter])
                list1_counter += 1
            else:
                result.append(list2[list2_counter])
                list2_counter += 1
    
    # Вызываем печать
    print_json(result)

def print_json(result):
    output_dictionary = {"list0": result}
    # форматируем полученный словарь в json и выводим его в stdout
    print(json.dumps(output_dictionary, ensure_ascii = False, indent = 2))

# ''' 
# ensure_ascii=False нужен, чтобы в выводе JSON корректно отображались любые символы, включая кириллицу (русские буквы), 
# а не в виде их escape-последовательностей \uXXXX. Это делает JSON читаемым для человека.
# 
#indent=2 задаёт отступы в выводимом JSON, 
# то есть форматирует JSON со структурированными отступами для лучшей наглядности, 
# а не в одну строку. Это облегчает визуальный разбор вывода.
# '''


if __name__=="__main__":
    main()
