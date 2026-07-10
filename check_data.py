import pandas as pd
import os
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()

project_address = os.getenv("address")
if not project_address:
    raise ValueError(".env 파일에 address 변수를 설정해주세요.")

base_path = Path(project_address) / "data"
xl = pd.ExcelFile(base_path / "2512_전력통계월보.xlsx")

sheets_to_check = ['1-8 월간실적요약', '7. 발전전력량(발전원별)', '10. 발전전력량(행정구역)']
for sheet in sheets_to_check:
    print(f"--- {sheet} ---")
    df = xl.parse(sheet)
    print(df.head(15))
    print("\n")
