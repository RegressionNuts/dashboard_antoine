import os
from datetime import datetime, timedelta


def check_last_updatetime(_path, freq: int = 7): 
    """
    Check if the last update time of a file is within the specified frequency.
    if it is, return True
    else return False
    """
    if not os.path.exists(_path):
        return False
    file_stat = os.stat(_path)
    update_time = datetime.fromtimestamp(file_stat.st_mtime).date()
    today = datetime.now().date()
    return (today - update_time).days < freq

def generate_query(page_name):
    if page_name == 'grains_wasde':
        table = 'snd_usda'
        query = f"SELECT * from {table}"
    else:
        raise ValueError(f"Unknown page name: {page_name}")
    return query