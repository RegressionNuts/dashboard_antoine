#----------------------------------------------
# universal setting file
#----------------------------------------------

from pydantic import BaseModel
import pandas as pd
from datetime import datetime
import os

DEFAULT_START = pd.Timestamp(f'{datetime.now().year-7}-01-01')
DEFAULT_END = pd.Timestamp.today() + pd.DateOffset(years=1)

class Settings(BaseModel):
    model_config = {'arbitrary_types_allowed': True}
    data_backend: str = os.getenv("DATA_BACKEND", "csv").lower()  # 'csv' | 'sql'
    url : str = 'mssql+pyodbc://@GSB_Prod?TrustedConnection=True'
    default_start: pd.Timestamp = DEFAULT_START
    default_end: pd.Timestamp = DEFAULT_END
    mode: str = os.getenv("MODE", "dev")
    SECRET_KEY: str = 'well_it_is_what_it_is'
    def update(self, **kwargs):
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        return self

SETTINGS = Settings()