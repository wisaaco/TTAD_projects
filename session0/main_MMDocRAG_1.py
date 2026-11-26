from pathlib import Path


def search_pattern():
    base_path = Path("data/MMDocRAG")

    records_2021 = {}
    
    records_2020 = {}

    
    for file in base_path.rglob("*.md"):
        
        print(file)
        content = file.read_text(encoding="utf-8")
        if "2021" in content:
            print("2021 found")
            records_2021[file] = "2021"
        if "2020" in content:
            records_2020[file] = "2020"
            
    #     break

    # print(records_2021)
    # print(records_2020)

    with open("logs_2020.txt", "w") as f:
        for key in records_2020.keys():
            f.write(str(key) + "\n")
        


# Crea un fichero CSV que guarde la relación de documento (path) y aparición de año 2021 o 2020 ?


if __name__ == "__main__":
    search_pattern()
