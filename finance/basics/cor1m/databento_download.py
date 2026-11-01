import os
import requests
import pandas as pd 
import matplotlib.pyplot as plt
import numpy as np
import databento as db
import pathlib

#ticker_list = ['QQQ','SPY','VIX']
file_path = "databento-data-2018-2026-SPX-VIX.parquet"
if not os.path.exists(file_path):
    ticker_list = ["VIX","SPX"]
    DATABENTO_TOKEN = os.environ.get('DATABENTO_TOKEN')
    client = db.Historical(DATABENTO_TOKEN)

    data = client.timeseries.get_range(
        dataset="OPRA.PILLAR",
        schema="ohlcv-1m",
        symbols=ticker_list,
        start="2018-01-01T20:00",
        end="2026-10-09T20:00",
    )

    df = data.to_df()
    df.to_parquet(file_path)
    print(f"{len(df):,d} trade(s) for {len(df['instrument_id'].unique()):,d} instrument(s)")
else:
    df = pd.read_parquet(file_path)
    print(df.columns)
    print(df.shape)

"""

docker run -it --env-file=.env -w $PWD -v /mnt:/mnt -p 8888:8888 pangyuteng/tasty bash


"""