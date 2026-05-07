import geopandas as gpd
import pandas as pd
import cloudscraper
from bs4 import BeautifulSoup
from flask import Flask,render_template
scraper=cloudscraper.create_scraper()
url="https://en.wikipedia.org/w/api.php"
params={
         "action":"parse",
         "page":"2026_Tamil_Nadu_Legislative_Assembly_election#Results_by_constituency",
         "format":"json",
         "prop":"text"


       }
headers={"User-Agent":"Map Bot (Educational Project)"}

response=scraper.get(url=url,params=params,headers=headers,timeout=10)
data=response.json()
html=data["parse"]["text"]["*"]
soup = BeautifulSoup(html, "html.parser")
tables = soup.find_all("table", class_="wikitable")
results = []

tn=gpd.read_file(r"C:\Users\piyus\Downloads\TAMIL NADU_ASSEMBLY.geojson")

pd.set_option("display.max_rows", None)      # show all rows
#print(tn["AC_NAME"])   # ← replace with actual column name
            

target_table=None
for table in tables:
    if "Runner Up" in table.get_text():
        target_table = table
        break

for row in target_table.find_all("tr"):
    cells=row.find_all(["td","th"])
    texts=[c.get_text(strip=True) for c in cells if c.get_text(strip=True)]
    j=-1
    for i in range(min(2,len(texts))):
        if texts[i].isdigit() and 1<=int(texts[i])<=234:
            j=i
            break
    if j==-1:
        continue

    if j+3<len(texts):
        results.append({
            "constituency":texts[j+1],
            "party":texts[j+3]
        })

results_df = pd.DataFrame(results)
print(results_df)
import re

def normalize_name(name):
    name = name.lower()
    # Remove sc/st markers (case-insensitive, with or without closing parenthesis)
    name = re.sub(r'\(sc\)?|\(st\)?', '', name, flags=re.IGNORECASE)

    name = name.replace('.', '')
    # Add space before parentheses if missing
    name = re.sub(r'([a-z])\(', r'\1 (', name)
    # Remove punctuation and extra spaces
    name = re.sub(r'[^a-z0-9 ]', ' ', name)
    name = re.sub(r'\s+', ' ', name).strip()
    return name



tn["norm_name"] = tn["AC_NAME"].apply(normalize_name)
results_df["norm_name"] = results_df["constituency"].apply(normalize_name)

# Manual mapping for the 16 stubborn constituencies
manual_map = {
    "tiruvottiyur": "thiruvottiyur",
    "sholingur": "sholinghur",
    "dr radhakrishnan naga": "rk nagar",
    "kilvaithinankuppam ": "kilvaithinankuppam ",
    "virugampakkam": "virugambakkam",
    "chepauk thiruvalliken": "chepauk thiruvallikeni",
    "palacodu": "palacode",
    "viluppuram": "villupuram",
    "vriddhachalam": "virudhachalam",
    "mettuppalayam": "mettupalayam",
    "coimbatore north": "coimbatore north",
    "coimbatore south": "coimbatore south",
    "manapparai": "manapaarai",
    "gandharvakottai ": "gandarvakottai ",
    "nilakkottai ": "nilakottai ",
    "colachel": "colachal"
}
manual_map = {k.strip(): v.strip() for k, v in manual_map.items()}
manual_map.update({
    "dr radhakrishnan naga": "rk nagar",
    "rk nagar": "rk nagar"
})

# Normalize first
tn["norm_name"] = tn["AC_NAME"].apply(normalize_name)
results_df["norm_name"] = results_df["constituency"].apply(normalize_name)

# Apply manual mapping
tn["norm_name"] = tn["norm_name"].apply(lambda x: manual_map.get(x, x))
results_df["norm_name"] = results_df["norm_name"].apply(lambda x: manual_map.get(x, x))


# Find the two Tiruchirappalli rows in GeoJSON
tiruchi_rows = tn[tn["AC_NAME"].str.contains("Tiruchirappalli", case=False)].index

# Assign East/West manually
tn.loc[tiruchi_rows[0], "norm_name"] = "tiruchirappalli east"
tn.loc[tiruchi_rows[1], "norm_name"] = "tiruchirappalli west"

# Normalize results accordingly
results_df["norm_name"] = results_df["norm_name"].replace({
    "tiruchirappalli east": "tiruchirappalli east",
    "tiruchirappalli west": "tiruchirappalli west"
})

# Merge
tn = tn.merge(results_df, on="norm_name", how="left")




import matplotlib.pyplot as plt

party_colors = {
    "TVK":     "#FFEE00",
    "DMK":     "#B8000C",
    "AIADMK":  "#04984C",
    "BJP":     "#FF9933",
    "INC":     "#00BFFF",
    "PMK":     "#606003",
    "CPI":     "#CC0606",
    "CPI(M)":  "#CC0000",
    "VCK":     "#7C06DC",   
    "AMMK":    "#8B0000",   
    "IUML":    "#008000",   
    "DMDK":    "#B0AD03",
    "IND":     "#808080"
}

tn["color"]=tn["party"].map(party_colors).fillna("#CCCCCC")

fig, ax=plt.subplots(figsize=(12, 16))
tn.plot(ax=ax, color=tn["color"], edgecolor="black", linewidth=0.2)
ax.set_title("2026 Tamil Nadu Election Results", fontsize=20, fontweight="bold")
ax.axis("off")

plt.tight_layout()
plt.show()

