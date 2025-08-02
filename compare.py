def compare_route_tables(table1, table2):
    set1 = set((e['prefix'], tuple(e['as_path'])) for e in table1)
    set2 = set((e['prefix'], tuple(e['as_path'])) for e in table2)

    only_in_1 = set1 - set2
    only_in_2 = set2 - set1

    return {
        "only_in_file1": list(only_in_1),
        "only_in_file2": list(only_in_2)
    }
