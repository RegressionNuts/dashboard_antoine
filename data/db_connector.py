#----------------------------------------------
# TO connect to the data base and get the data
#----------------------------------------------
import pandas as pd
from sqlalchemy import create_engine, inspect
from dash_setting import SETTINGS

class DBConnector:
    def __init__(self):
        self.db_url = SETTINGS.url

    def download_data(self, query):
        try:
            CONN = create_engine(self.db_url, connect_args={"timeout": 120} )
            df = pd.read_sql(query, con=CONN)
            return df
        except Exception as e:
            print(f"Error occurred: {e}")
            return pd.DataFrame()
        finally:
            CONN.dispose()

db_connector = DBConnector()