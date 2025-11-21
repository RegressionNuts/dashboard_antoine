import pandas as pd

def dash_round_data(_df: pd.DataFrame, columns: list[str] = [], digits: int = 3):
    list_data = _df.to_dict('records')
    columns = columns if columns else _df.columns.tolist()
    for _dict in list_data:
        for col in columns:
            if col in _dict and isinstance(_dict[col], float):
                _dict[col] = round(_dict[col], digits)
    return list_data