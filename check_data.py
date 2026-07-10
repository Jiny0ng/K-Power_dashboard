import pandas as pd
import os

base_path = "/Users/park_jinyong/Desktop/AIAX/K-Power_Dashboard/data"
xl = pd.ExcelFile(f"{base_path}/2512_전력통계월보.xlsx")

sheets_to_check = ['1-8 월간실적요약', '7. 발전전력량(발전원별)', '10. 발전전력량(행정구역)']
for sheet in sheets_to_check:
    print(f"--- {sheet} ---")
    df = xl.parse(sheet)
    print(df.head(15))
    print("\n")
