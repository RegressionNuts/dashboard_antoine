import os
import pandas as pd
import numpy as np
from data.data_utils import check_last_updatetime, generate_query
from data.db_connector import db_connector

# try to do something similar like this 
GRAINS_PATH_MAP = {'grains_wasde':'data/grains_wasde.csv'}
class GrainsDataLoader:
    def __init__(self,page_name,reload_freq = 7):
        '''
        reload_freq: days
        '''
        self.page_name = page_name
        self.cache_path = GRAINS_PATH_MAP.get(page_name,'')
        self.reload_freq = reload_freq
        self.DBConnector = db_connector

    def load_data(self,force_reload = False):
        # Load data from cache or database
        if force_reload or not (self.cache_path and check_last_updatetime(self.cache_path, self.reload_freq)):
            # Load data from database
            query = generate_query(self.page_name)
            self.data = db_connector.download_data(query)
            # Save data to cache
            os.makedirs(os.path.dirname(self.cache_path), exist_ok=True)
            self.data.to_csv(self.cache_path, index=False)
        else:
            try:
                self.data = pd.read_csv(self.cache_path)
            except Exception as e:
                print(f"Error loading cached data: {e}")
                self.data = None
        
        return self.data