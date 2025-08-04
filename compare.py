def compare_route_tables(table1, table2):
    """
    Compare two BGP route tables including prefix, AS path, local preference,
    MED, and next hop.

    Parameters:
        table1, table2: Lists of dicts with keys 'prefix', 'as_path', 'local_pref',
                        'med', and 'next_hop'.

    Returns:
        dict with keys:
            - 'only_in_file1': routes in table1 but not in table2
            - 'only_in_file2': routes in table2 but not in table1
        Each route represented as a tuple:
        (prefix, as_path tuple, local_pref, med, next_hop)
    """
    def route_key(entry):
        return (
            entry.get('prefix'),
            tuple(entry.get('as_path', [])),
            entry.get('local_pref'),
            entry.get('med'),
            entry.get('next_hop')
        )
    
    set1 = set(route_key(e) for e in table1)
    set2 = set(route_key(e) for e in table2)

    only_in_file1 = set1 - set2
    only_in_file2 = set2 - set1

    return {
        'only_in_file1': list(only_in_file1),
        'only_in_file2': list(only_in_file2)
    }
