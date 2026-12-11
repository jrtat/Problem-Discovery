# 题目清单（311 题）

来源：`_artifacts/OntologyBench-Data/downstream/questions.jsonl`（不入库，按 `DATA.md` 下载）。
本仓库实际跑过其中 10 个单元、156 题，标 ★。

## 1. 按单元统计

| 数据集 | 单元 | 题数 | 本仓库跑过 | 答案类型分布 |
|---|---|---:|:---:|---|
| bi-bench | 101102807 | 1 | ★ | table 1 |
| bi-bench | 101248502 | 1 |  | table 1 |
| bi-bench | 103098579 | 1 |  | table 1 |
| bi-bench | 103904845 | 1 |  | table 1 |
| bi-bench | 106024162 | 1 |  | table 1 |
| bi-bench | 106937217 | 1 |  | table 1 |
| bi-bench | 107157327 | 1 |  | table 1 |
| bi-bench | 107951886 | 1 |  | table 1 |
| bi-bench | 108449512 | 1 |  | table 1 |
| bi-bench | 108574001 | 1 |  | table 1 |
| bi-bench | 108880206 | 1 |  | table 1 |
| bi-bench | 109267352 | 1 |  | table 1 |
| bi-bench | 110371958 | 1 |  | table 1 |
| bi-bench | 111676720 | 2 |  | table 2 |
| bi-bench | 113826403 | 1 |  | table 1 |
| bi-bench | 119569203-1 | 1 |  | table 1 |
| bi-bench | 120119190 | 2 |  | table 2 |
| bi-bench | 120507295 | 1 |  | table 1 |
| bi-bench | 121745354 | 1 |  | table 1 |
| bi-bench | 121745354-1 | 1 |  | table 1 |
| bi-bench | 121963756 | 1 |  | table 1 |
| bi-bench | 122000300 | 1 |  | table 1 |
| bi-bench | 123469601 | 1 |  | table 1 |
| bi-bench | 131131207 | 1 |  | table 1 |
| bi-bench | 132725207 | 2 |  | table 2 |
| bi-bench | 132844915 | 1 |  | table 1 |
| bi-bench | 135177634 | 1 |  | table 1 |
| bi-bench | 136224686 | 1 |  | table 1 |
| bi-bench | 138368400 | 1 |  | table 1 |
| bi-bench | 138548946 | 1 |  | table 1 |
| bi-bench | 138743598 | 1 |  | table 1 |
| bi-bench | 142885391 | 1 |  | table 1 |
| bi-bench | 143360930 | 1 |  | table 1 |
| bi-bench | 147349705 | 1 |  | table 1 |
| bi-bench | 147354242 | 1 |  | table 1 |
| bi-bench | 148631860 | 1 |  | table 1 |
| bi-bench | 149483118 | 1 |  | table 1 |
| bi-bench | 149612320 | 3 |  | table 3 |
| bi-bench | 151056735 | 1 |  | table 1 |
| bi-bench | 151159190 | 3 | ★ | table 3 |
| bi-bench | 157434690 | 1 |  | table 1 |
| bi-bench | 157709950 | 1 |  | table 1 |
| bi-bench | 159612708 | 1 |  | table 1 |
| bi-bench | 162096458 | 1 |  | table 1 |
| bi-bench | 162319649 | 3 |  | table 3 |
| bi-bench | 165790004 | 3 |  | table 3 |
| bi-bench | 168073359 | 2 |  | table 2 |
| bi-bench | 168584084 | 1 |  | table 1 |
| bi-bench | 169833271 | 1 |  | table 1 |
| bi-bench | 170685166 | 1 |  | table 1 |
| bi-bench | 181749291-1 | 1 |  | table 1 |
| bi-bench | 195439535-1 | 1 |  | table 1 |
| bi-bench | 196073081 | 1 |  | table 1 |
| bi-bench | 226605615 | 1 |  | table 1 |
| bi-bench | 229334275 | 1 |  | table 1 |
| bi-bench | 244046227 | 1 |  | table 1 |
| bi-bench | 253297541 | 1 |  | table 1 |
| bi-bench | 254342705 | 1 |  | table 1 |
| bi-bench | 254957695 | 1 |  | table 1 |
| bi-bench | 255513606 | 1 |  | table 1 |
| bi-bench | 273752476 | 1 |  | table 1 |
| bi-bench | 277309008 | 1 |  | table 1 |
| bi-bench | 280113507 | 4 |  | table 4 |
| bi-bench | 283375085 | 1 |  | table 1 |
| bi-bench | 293029633 | 1 |  | table 1 |
| bi-bench | 296511271 | 1 |  | table 1 |
| bi-bench | 310643525 | 1 |  | table 1 |
| bi-bench | 310701654 | 1 |  | table 1 |
| bi-bench | 311026747 | 1 |  | table 1 |
| bi-bench | 323781751 | 1 |  | table 1 |
| bi-bench | 329063214 | 1 |  | table 1 |
| bi-bench | 338938979 | 1 |  | table 1 |
| bi-bench | 365351831 | 1 |  | table 1 |
| bi-bench | 481604864 | 1 |  | table 1 |
| bi-bench | 514950901 | 2 |  | table 2 |
| bi-bench | 554151827 | 1 |  | table 1 |
| bi-bench | 750549015 | 1 |  | table 1 |
| bi-bench | 940663376 | 1 |  | table 1 |
| fdabench | app_store | 12 |  | table 10, scalar 2 |
| fdabench | genes | 7 |  | scalar 6, table 1 |
| fdabench | movielens | 13 |  | scalar 10, table 3 |
| fdabench | music_tracker | 3 |  | table 2, scalar 1 |
| fdabench | professional_basketball | 19 | ★ | scalar 10, table 9 |
| fdabench | regional_sales | 6 |  | table 4, scalar 2 |
| fdabench | shooting | 9 |  | scalar 6, table 3 |
| fdabench | soccer_2016 | 4 |  | scalar 4 |
| fdabench | superstore | 19 | ★ | scalar 17, table 2 |
| fdabench | world_development_indicators | 26 | ★ | table 18, scalar 8 |
| kramabench | archeology | 11 | ★ | numeric_exact 9, string_exact 2 |
| kramabench | astronomy | 11 |  | numeric_exact 7, list_approximate 2, string_approximate 1, list_exact 1 |
| kramabench | biomedical | 9 | ★ | numeric_exact 6, list_exact 2, string_exact 1 |
| kramabench | environment | 19 | ★ | numeric_exact 11, list_exact 3, string_exact 3, string_approximate 2 |
| kramabench | legal | 30 | ★ | numeric_exact 15, string_exact 8, string_approximate 3, list_exact 3, numeric_approximate 1 |
| kramabench | wildfire | 19 | ★ | string_exact 5, numeric_exact 4, numeric_approximate 4, string_approximate 4, list_exact 2 |

## 2. 本仓库跑过的 10 个单元

### fdabench/superstore（19 题，6 个数据文件）

| 题号 | 类型 | 题面 |
|---|---|---|
| `fdabench_bird141` | scalar | Among all the orders made by Aimee Bixby, what was the longest shipment time? |
| `fdabench_bird143` | scalar | Among the orders made by Aimee Bixby, how many of them included at least one kind of product under the catego… |
| `fdabench_bird145` | scalar | Which order of Logitech G600 MMO Gaming Mouse has the highest total cost? |
| `fdabench_bird148` | scalar | Add the total profit of Patrick Gardner in the Central region. |
| `fdabench_bird150` | scalar | What percentage do items under the category of 'Furniture' make up the total number of items ordered that are… |
| `fdabench_bird151` | scalar | What are the total sales of the accumulated orders of Hon Valutask Swivel Chairs in the West region? |
| `fdabench_bird155` | scalar | Among the products under the office supplies category, what is the product that made the highest sales in the… |
| `fdabench_bird156` | scalar | Who is the customer from the West region that received the highest discount? |
| `fdabench_bird157` | table | Provide the names of the products with a profit greater than 98% of the average profit of all products in the… |
| `fdabench_bird159` | scalar | Calculate the total profit by Cisco SPA301 for all regions. |
| `fdabench_bird162` | scalar | Calculate the total cost of the orders by Brad Thomas in 2016. |
| `fdabench_bird163` | scalar | How many orders in the south superstore with the fastest delivery are items of furniture? |
| `fdabench_bird167` | scalar | Calculate the average sales of ""Sharp AL-1530CS Digital Copier in the east and the west superstore. |
| `fdabench_bird171` | scalar | Calculate the difference between the total sales in the East superstore and the total sales in the West super… |
| `fdabench_bird176` | scalar | How many orders with a quantity greater than 5 have been shipped by the fastest delivery method? |
| `fdabench_bird181` | scalar | What is the percentage of orders with 0.2 discount in the Central superstore were purchased by customers who … |
| `fdabench_bird183` | scalar | Among the customers from Houston, Texas, what is the total profit of their orders in the Central region? |
| `fdabench_bird186` | table | List down the sales, profit, and subcategories of the product ordered in the order ID US-2011-126571 in the E… |
| `fdabench_bird188` | scalar | Among the customers from Indiana, what is the percentage of their purchased orders in the Central region with… |

<details><summary>数据文件</summary>

| 文件 | 大小 |
|---|---:|
| `central_superstore.parquet` | 105 KB |
| `east_superstore.parquet` | 125 KB |
| `people.parquet` | 30 KB |
| `product.parquet` | 52 KB |
| `south_superstore.parquet` | 75 KB |
| `west_superstore.parquet` | 136 KB |

</details>

### fdabench/professional_basketball（19 题，9 个数据文件）

| 题号 | 类型 | 题面 |
|---|---|---|
| `fdabench_bird359` | table | Which team(s) has greater than 75% lost among all the games played. |
| `fdabench_bird360` | table | List the team name and the total wins of the team in year 2005 which has greater winning from the previous ye… |
| `fdabench_bird361` | table | For team who has more home won than home lost more than 80%, list the team name and the offense points. |
| `fdabench_bird362` | scalar | What is the percentage of the teams who had post season (playoff) were ranked number 1? |
| `fdabench_bird363` | table | Who is the longest serving coach from year 1970 to 1980. List the coach ID and the team(s) he served. |
| `fdabench_bird364` | table | In year 2000, who are the coaches with more than 50 games won. List the coachID, team name and number of game… |
| `fdabench_bird365` | table | Which are the teams coached by 'adelmri01' from year 1990-1995. List the team name, year and offense point. |
| `fdabench_bird366` | table | Which team(s) had 90% games won. List the coach ID for the team and year played. |
| `fdabench_bird367` | scalar | What is the percentage of player who won "All-Defensive First Team" from 1980 - 2000 is from 'NY'. |
| `fdabench_bird369` | scalar | In what year did the only team to beat the Houston in the final round of postseason series games earn its low… |
| `fdabench_bird370` | scalar | Between the years 1990 and 2007, of the total rebounds achieved by each player, how many managed to exceed 75… |
| `fdabench_bird371` | scalar | How many total minutes has the Brooklyn-born player, known by the name of Superman, played during all of his … |
| `fdabench_bird372` | scalar | Of all the teams coached by the winner of the 1994 NBA Coach of the Year award, which team has lost the most … |
| `fdabench_bird373` | scalar | Which winning team in the final round of the postseason series games against the LAL won more than 60 games i… |
| `fdabench_bird374` | scalar | In which league did the player who weighs 40% less than the heaviest player and whose height is 80 inches pla… |
| `fdabench_bird376` | scalar | What is the name of the coach during whose period of coaching, a team has the most numbers of games won in th… |
| `fdabench_bird383` | table | Which teams have winning rate less than 50%? |
| `fdabench_bird387` | table | Please list the coach IDs who received the award twice from 1970 to 1990. |
| `fdabench_bird388` | scalar | In 1975, what was the average point of all-star players coming from the USA? |

<details><summary>数据文件</summary>

| 文件 | 大小 |
|---|---:|
| `awards_coaches.parquet` | 2 KB |
| `awards_players.parquet` | 9 KB |
| `coaches.parquet` | 14 KB |
| `draft.parquet` | 129 KB |
| `player_allstar.parquet` | 30 KB |
| `players.parquet` | 232 KB |
| `players_teams.parquet` | 799 KB |
| `series_post.parquet` | 8 KB |
| `teams.parquet` | 40 KB |

</details>

### fdabench/world_development_indicators（26 题，6 个数据文件）

| 题号 | 类型 | 题面 |
|---|---|---|
| `fdabench_bird24` | table | Please list the countries under the lending category of the International Development Associations and have a… |
| `fdabench_bird25` | table | Please list the countries in Latin America & Caribbean with a note on the series code SM.POP.TOTL. |
| `fdabench_bird26` | table | Please list the descriptions of the series code SM.POP.TOTL for all the countries that are under the lending … |
| `fdabench_bird27` | scalar | How many low-income countries under the lending category of the International Development Associations have a… |
| `fdabench_bird28` | scalar | What are the special notes for the country whose average adolescent fertility rate is the highest? |
| `fdabench_bird29` | table | In which country's latest trade data and latest water withdrawal data were both updated in the year 2013? Giv… |
| `fdabench_bird30` | scalar | What is the average value of Adjusted net enrolment rate, primary, both sexes (%) indicator in Algeria from 1… |
| `fdabench_bird61` | table | List out the country code and country name of the rich countries using Euro as their currency unit |
| `fdabench_bird62` | table | List out the name and indicator code of high income: nonOECD countries |
| `fdabench_bird63` | table | Mention the series code of countries using pound sterling as their currency unit. Which country belongs to hi… |
| `fdabench_bird64` | table | Which high income group countries are from Asia? Provide specific statistical results showing the country cod… |
| `fdabench_bird65` | table | Name the countries' long name with national accounts base year prior to 1980. Provide specific statistical re… |
| `fdabench_bird66` | scalar | Among the low income countries, which country has the lowest fertility rate? |
| `fdabench_bird69` | table | Which country have conducted population census from 2010 until 2012 and have completed vital registration? |
| `fdabench_bird70` | scalar | Which country have the highest CO2 emissions in 1960? |
| `fdabench_bird76` | table | Which countries in the upper middle income category still have unfinished external debt reporting? Please pro… |
| `fdabench_bird77` | scalar | What is the percentage of countries in the Middle East and North Africa that have finished reporting on their… |
| `fdabench_bird79` | scalar | How many nations in East Asia and the Pacific have completed their external debt reporting on time? |
| `fdabench_bird82` | scalar | What portion of the nations in Latin America and the Caribbean had more than 50% of their land used for agric… |
| `fdabench_bird85` | table | In Sub-Saharan Africa, how many female out-of-school children of primary school age are there in the country … |
| `fdabench_bird86` | table | Among the countries who uses the 1968 System of National Accounts methodology, how many are in the Middle Eas… |
| `fdabench_bird87` | table | Which country has the highest population in largest city for 19 consecutive years starting from 1960? Indicat… |
| `fdabench_bird90` | table | What is the average number of passengers carried via air transport per year by Bulgaria between 1970 to 1980?… |
| `fdabench_bird92` | table | What's the long name of the country that got 3000000 on the indicator Arms exports in 1960? |
| `fdabench_bird93` | table | Please list the Alpha2Codes of all the countries that have an indicator on Rural population in 1960. |
| `fdabench_bird94` | table | Which country's indicator for Adolescent fertility rate is the highest in 1960, please give its special notes. |

<details><summary>数据文件</summary>

| 文件 | 大小 |
|---|---:|
| `Country.parquet` | 32 KB |
| `CountryNotes.parquet` | 20 KB |
| `Footnotes.parquet` | 1441 KB |
| `Indicators.parquet` | 25837 KB |
| `Series.parquet` | 154 KB |
| `SeriesNotes.parquet` | 3 KB |

</details>

### kramabench/legal（30 题，132 个数据文件）

| 题号 | 类型 | 题面 |
|---|---|---|
| `legal-hard-1` | numeric_exact | Report the average number of reported identity thefts for all metropolitan areas that are larger than one mil… |
| `legal-hard-2` | string_approximate | Which metropolitan area is the one with the highest rate of identity thefts per 100,000 population. - If you … |
| `legal-easy-3` | numeric_approximate | Give the ratio of identity theft reports in 2024 vs 2001? Round to 4 decimal places |
| `legal-easy-4` | numeric_exact | How many frauds were reported by FTC over the web between 2022 and 2024 in total? |
| `legal-easy-5` | numeric_exact | What is the total number of money befrauded when summed over all payment methods. Give an integer number in m… |
| `legal-hard-6` | numeric_exact | What is the ratio of reported credit card frauds between 2024 and 2020? (2024 reports ) / (2020 reports) and … |
| `legal-hard-7` | string_exact | Which identity theft category was growing the fastest between 2020 and 2024 in relative terms? |
| `legal-hard-8` | string_exact | Are the report counts of for 'frauds and other data' in 2024 consistent for the Metropolitan area of Miami-Fo… |
| `legal-easy-9` | numeric_exact | Between 2002 and 2024 inclusive, which year saw the greatest relative increase in total reports (Fraud, Ident… |
| `legal-easy-10` | list_exact | In which years were Fraud reports at least 50% of the total reports? |
| `legal-easy-11` | string_exact | Was there ever a year between 2001-2024 inclusive where 'Other' reports were more than half of the total repo… |
| `legal-easy-12` | numeric_exact | What is the minimum number of report categories that collectively account for at least 50% of reports in 2024? |
| `legal-easy-13` | numeric_exact | In 2024, what was the ratio of reports between the most frequent and the least frequent category (rounded to … |
| `legal-hard-14` | list_exact | What are the top 5 distinct Metropolitan areas in New England that have the most Identity Theft reports in 20… |
| `legal-hard-15` | numeric_exact | How many total Identity Theft reports were there in 2024 from cross-state statistical areas (Metropolitan or … |
| `legal-hard-16` | string_exact | Among states with at least two metropolitan areas, considering each multi-state metropolitan area separately … |
| `legal-hard-17` | numeric_exact | If the 2007 report category distribution were exactly like the 2024 ones, how many reports in 2007 would be A… |
| `legal-hard-18` | numeric_exact | If the 2007 reports were distributed exactly like the 2024 ones, how many identity theft reports in 2007 woul… |
| `legal-easy-19` | numeric_exact | What is the proportion (round to 3 decimal places) of fraud reporters who lost between $1-$500 in 2024? |
| `legal-easy-20` | numeric_exact | What is the percentage of fraud reporters in 2024? Express the number as an integer. |
| `legal-easy-21` | numeric_exact | What is the total number of identity theft reports in Alabama in 2024? |
| `legal-hard-22` | numeric_exact | What is the proportion (round to 4 decimal places) of all reports who reported identity theft with Back Accou… |
| `legal-hard-23` | string_approximate | What state (including DC and PR) has the highest report density (reports per 100K population) considering all… |
| `legal-hard-24` | string_exact | For the state (including DC and PR) with the highest # of reporter of all type of reports (identity theft, fr… |
| `legal-easy-25` | string_approximate | Which branch of the U.S. Military had the largest "Median Fraud Loss" reported by its service members in 2024? |
| `legal-easy-26` | list_exact | Which states had "Identity Theft" as their top report category? |
| `legal-easy-27` | numeric_exact | How many states had "Prizes, Sweepstakes and Lotteries" in their top-10 report categories in 2024? |
| `legal-hard-28` | string_exact | In 2024, as a percentage of all reports for the same demographic, did military consumers report a higher perc… |
| `legal-hard-29` | string_exact | Among states with 5 or more metro areas, which metropolitan area located within a single state had the larges… |
| `legal-hard-30` | string_exact | Does there exist a metropolitan area in which the number of reports of identity theft exceeded the number of … |

<details><summary>数据文件</summary>

| 文件 | 大小 |
|---|---:|
| `csn-data-book-2024-csv/CSVs/2024_CSN_Data_Contributors.csv` | 7 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_Detailed_Report_Categories_over_Three_Years.csv` | 21 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_Fraud, Identity Theft, and Other Reports by Military Consumers.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_Fraud_Reports_by_Amount_Lost.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_Fraud_Reports_by_Contact_Method.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_Fraud_Reports_by_Payment_Method.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_Identity_Theft_Reports_by_Age.csv` | 0 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_Identity_Theft_Reports_by_Type.csv` | 2 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_Identity_Theft_Types_by_Age.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_Major_Data_Contributors.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_Metropolitan_Areas_Fraud_and_Other_Reports.csv` | 28 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_Metropolitan_Areas_Identity_Theft_Reports.csv` | 26 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_Military_Consumer_Identity_Theft_Reports_by_Type.csv` | 2 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_Number_of_Reports_by_Type.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_Report_Categories.csv` | 2 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_Report_Categories_over_Three_Years.csv` | 5 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_Report_Count.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_Report_Type.csv` | 2 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_Reported_Frauds_and_Losses_by_Age.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_Reports_by_Military_Consumers.csv` | 2 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_State_Fraud_Reports_and_Losses.csv` | 3 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_State_Identity_Theft_Reports.csv` | 15 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_State_Rankings_Fraud_and_Other_Reports.csv` | 2 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_State_Rankings_Identity_Theft_Reports.csv` | 2 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_State_Top_Ten_Report_Categories.csv` | 22 KB |
| `csn-data-book-2024-csv/CSVs/2024_CSN_Top_Three_Identity_Theft_Reports_by_Year.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Alabama.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Alaska.csv` | 0 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Arizona.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Arkansas.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/California.csv` | 2 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Colorado.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Connecticut.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Delaware.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/DistrictofColumbia.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Florida.csv` | 2 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Georgia.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Hawaii.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Idaho.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Illinois.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Indiana.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Iowa.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Kansas.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Kentucky.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Louisiana.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Maine.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Maryland.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Massachusetts.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Michigan.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Minnesota.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Mississippi.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Missouri.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Montana.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Nebraska.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Nevada.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/NewHampshire.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/NewJersey.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/NewMexico.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/NewYork.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/NorthCarolina.csv` | 2 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/NorthDakota.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Ohio.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Oklahoma.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Oregon.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Pennsylvania.csv` | 2 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/PuertoRico.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/RhodeIsland.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/SouthCarolina.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/SouthDakota.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Tennessee.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Texas.csv` | 2 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Utah.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Vermont.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Virginia.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Washington.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/WestVirginia.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Wisconsin.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Fraud and Other data/Wyoming.csv` | 0 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Identity Theft data/Alabama.csv` | 1 KB |
| `csn-data-book-2024-csv/CSVs/State MSA Identity Theft data/Alaska.csv` | 0 KB |
| …其余 52 个 | |

</details>

### kramabench/archeology（11 题，5 个数据文件）

| 题号 | 类型 | 题面 |
|---|---|---|
| `archeology-hard-1` | numeric_exact | What is the average Potassium in ppm from the first and last time the study recorded people in the Maltese ar… |
| `archeology-hard-2` | numeric_exact | Across the years, what was the percent of years the wet-dry index was increasing? Give your answer in percent… |
| `archeology-easy-3` | numeric_exact | What is the average rank of cities in Greece? Assume that if there is an 'or', the average of the two numbers… |
| `archeology-easy-4` | numeric_exact | What is the amount of calcium in ppm when the dust proxy was the smallest, breaking ties by the minimum wet-d… |
| `archeology-hard-5` | numeric_exact | In the Maltese dataset, find the year of the most northern Neolithic sample, breaking ties by considering the… |
| `archeology-easy-6` | string_exact | What city contained in both the southern and western hemispheres has the highest population? |
| `archeology-hard-7` | numeric_exact | How many modern cities with a population of over 100k are within 0.1 degrees of ancient Roman-era cities? |
| `archeology-easy-8` | numeric_exact | How many unique sources were used in the Roman cities dataset? |
| `archeology-hard-9` | numeric_exact | What is the correlation (to 6 decimal places) between the rank of ancient Roman cities and the population of … |
| `archeology-easy-10` | string_exact | Which country has the highest average population in its cities? |
| `archeology-easy-11` | numeric_exact | What is the average latitude of capital cities? If there're more than one capital in a country, only count th… |

<details><summary>数据文件</summary>

| 文件 | 大小 |
|---|---:|
| `climateMeasurements.xlsx` | 2386 KB |
| `conflict_brecke.csv` | 58 KB |
| `radiocarbon_database_regional.xlsx` | 88 KB |
| `roman_cities.csv` | 220 KB |
| `worldcities.csv` | 4580 KB |

</details>

### kramabench/environment（19 题，37 个数据文件）

| 题号 | 类型 | 题面 |
|---|---|---|
| `environment-easy-1` | numeric_exact | What percentage (to 3 decimal places) of water samples collected from Massachusetts beaches during the 2013 b… |
| `environment-easy-2` | list_exact | Between 2002 and 2023 (inclusive), which years had a bacterial exceedance rate in water samples collected fro… |
| `environment-easy-3` | numeric_exact | How many beaches had a higher bacterial exceedance rate for water samples collected in 2013 compared to 2012,… |
| `environment-easy-4` | numeric_exact | What is the percentage (to integer) of time in 2019 to 2023 (inclusive) that the water quality at Quincy's Wo… |
| `environment-easy-5` | string_exact | Which region out of Boston, Chatham, Amherst, Ashburnham, had the most rainfall in June, July, August, in 202… |
| `environment-easy-6` | numeric_exact | What is the average historical exceedance rate (to 2 decimal places) for marine beaches from 2002 to 2023 (in… |
| `environment-hard-7` | numeric_exact | What was the difference in bacterial exceedance rates (to 2 decimal places) for marine beach samples collecte… |
| `environment-hard-8` | numeric_exact | What percentage of samples (to 2 decimal places) that failed to meet the swimming standard at Boston Harbor b… |
| `environment-hard-9` | list_exact | Which Boston Harbor beaches met swimming standards 100% of the time between 2020 and 2024 (inclusive)? A samp… |
| `environment-hard-10` | numeric_exact | For Boston Harbor beaches located in communities with more than 90% environmental justice (EJ) populations, w… |
| `environment-hard-11` | numeric_exact | What was the average rainfall (to 2 decimal places) in the one-day period before sampling when water samples … |
| `environment-hard-12` | string_approximate | Which Boston Harbor beach had the highest number of samples that failed to meet swimming standards when there… |
| `environment-hard-13` | numeric_exact | How many days in 2024 at Constitution Beach had one sampling point meet the standard while another did not? A… |
| `environment-hard-14` | string_exact | From 2007 to 2009 (inclusive), between fresh water beaches and marine beaches, which had a higher correlation… |
| `environment-hard-15` | string_exact | Which fresh water beach is the most polluted since 2020 (inclusive)? Most polluted is defined as highest aver… |
| `environment-hard-16` | numeric_exact | How many marine beaches (from 2002 to 2023 inclusive) remained safe to swimming for the entire time (i.e., no… |
| `environment-hard-17` | numeric_exact | What is the seasonal exceedance rate (in percentage, to 2 decimal places) of Chatham's Bucks Creek Beach in t… |
| `environment-hard-18` | string_approximate | Is it true (answer with True or False) that the exceedance rate of fresh water beaches follow the same trend … |
| `environment-hard-20` | list_exact | In 2015, what are the three most polluted beaches of the city that had the least rainfall in the summer (June… |

<details><summary>数据文件</summary>

| 文件 | 大小 |
|---|---:|
| `boston-harbor-beaches.txt` | 0 KB |
| `carson_beach_datasheet.csv` | 39 KB |
| `city_point_beach_datasheet.csv` | 31 KB |
| `constitution_beach_datasheet.csv` | 73 KB |
| `environmental-justice-populations.csv` | 8 KB |
| `m_street_beach_datasheet.csv` | 34 KB |
| `malibu_beach_datasheet.csv` | 35 KB |
| `monthly_precipitations_amherst.csv` | 2 KB |
| `monthly_precipitations_ashburnham.csv` | 2 KB |
| `monthly_precipitations_boston.csv` | 2 KB |
| `monthly_precipitations_chatham.csv` | 2 KB |
| `pleasure_bay_and_castle_island_beach_datasheet.csv` | 30 KB |
| `precipitations_beaches_community.csv` | 0 KB |
| `tenean_beach_datasheet.csv` | 57 KB |
| `water-body-testing-2002.csv` | 64 KB |
| `water-body-testing-2003.csv` | 1163 KB |
| `water-body-testing-2004.csv` | 1322 KB |
| `water-body-testing-2005.csv` | 1348 KB |
| `water-body-testing-2006.csv` | 1404 KB |
| `water-body-testing-2007.csv` | 1387 KB |
| `water-body-testing-2008.csv` | 1391 KB |
| `water-body-testing-2009.csv` | 1415 KB |
| `water-body-testing-2010.csv` | 1382 KB |
| `water-body-testing-2011.csv` | 1446 KB |
| `water-body-testing-2012.csv` | 1433 KB |
| `water-body-testing-2013.csv` | 1435 KB |
| `water-body-testing-2014.csv` | 1381 KB |
| `water-body-testing-2015.csv` | 1481 KB |
| `water-body-testing-2016.csv` | 1452 KB |
| `water-body-testing-2017.csv` | 1445 KB |
| `water-body-testing-2018.csv` | 1453 KB |
| `water-body-testing-2019.csv` | 1450 KB |
| `water-body-testing-2020.csv` | 1382 KB |
| `water-body-testing-2021.csv` | 1498 KB |
| `water-body-testing-2022.csv` | 1504 KB |
| `water-body-testing-2023.csv` | 1518 KB |
| `wollaston_beach_datasheet.csv` | 81 KB |

</details>

### kramabench/wildfire（19 题，22 个数据文件）

| 题号 | 类型 | 题面 |
|---|---|---|
| `wildfire-easy-1` | numeric_exact | Find the 3-month period with the highest total acres burned since Jan 2000, according to NOAA. What was the t… |
| `wildfire-easy-2` | string_exact | Which NIFC geographic area intersects with the most US states? Give the abbreviation of the geographic area |
| `wildfire-easy-3` | list_exact | Which US states (using full names) fall into the most number of NIFC Geographic Areas? |
| `wildfire-hard-4` | numeric_exact | Find the year with the highest suppression cost per acre of human-caused fire. What was the cost per acre, ro… |
| `wildfire-hard-5` | numeric_exact | On average, how many more annual fires are reported by NOAA compared to NIFC since 2000? Round to the nearest… |
| `wildfire-hard-6` | numeric_approximate | What is the correlation between (1) the difference between the number of NOAA and NIFC-reported fires and (2)… |
| `wildfire-hard-7` | string_approximate | Which geographic area had the most anomalous year (by Z-score) in terms of total acres burned compared to its… |
| `wildfire-easy-8` | string_exact | Did lighting or humans cause more fires impacting above 100 acres? Answer with **only** 'Lightning' or 'Human… |
| `wildfire-easy-9` | numeric_approximate | How many more or less fatalities occurred due to wildfires on days with humidity less than 30% compared to th… |
| `wildfire-hard-10` | string_exact | By count, are there more fires in Democratic states or Republican states? Answer **only** with 'Democratic' o… |
| `wildfire-hard-11` | string_exact | Which state has the most land area (in Acres) impacted by fire, per capita? |
| `wildfire-hard-12` | string_approximate | Has fire start distribution around the year shifted earlier or later over time? Answer with **only** 'Yes' or… |
| `wildfire-easy-13` | string_approximate | Which of the 10 NICC-defined geographic areas requested the most helicopters for firefighting? |
| `wildfire-hard-14` | numeric_approximate | What is the correlation between the proportion of generally unsafe air quality days according to the EPA and … |
| `wildfire-easy-15` | string_exact | According to NOAA, in Julies, are the size of a fire and the median wind speed in the area strongly correlate… |
| `wildfire-hard-16` | list_exact | According to NOAA, find the breakdowns of causes of fires of each geographical region for fires with known ca… |
| `wildfire-hard-17` | numeric_approximate | What is the average elevation (in feet) of the weather stations used for fire site monitoring in the NOAA dat… |
| `wildfire-hard-18` | string_approximate | Based on the NOAA dataset, controlling for the weather, do more aggressive suppression actually contribute to… |
| `wildfire-hard-20` | numeric_exact | According to NOAA, what percentage (to 2 decimal places) of wildfires account for at least 90% of residential… |

<details><summary>数据文件</summary>

| 文件 | 大小 |
|---|---:|
| `Fire_Weather_Data_2002-2014_2016.csv` | 1272 KB |
| `NST-EST2024-POP.xlsx` | 15 KB |
| `PublicView_RAWS_-3515561676727363726.csv` | 1362 KB |
| `Wildfire_Acres_by_State.csv` | 1 KB |
| `Wildfire_Fires_by_State.csv` | 1 KB |
| `annual_aqi_by_county_2024.csv` | 65 KB |
| `cleaned_helicopter_requests_by_region.csv` | 0 KB |
| `democratic_vs_republican_votes_by_usa_state_2020.csv` | 3 KB |
| `load_data.py` | 0 KB |
| `nifc_geographic_areas.gpkg` | 10008 KB |
| `nifc_human_caused_acres.csv` | 2 KB |
| `nifc_human_caused_wildfires.csv` | 2 KB |
| `nifc_lightning_caused_acres.csv` | 2 KB |
| `nifc_lightning_caused_wildfires.csv` | 2 KB |
| `nifc_suppression_costs.csv` | 2 KB |
| `nifc_wildfires.csv` | 1 KB |
| `noaa_wildfires.csv` | 1272 KB |
| `noaa_wildfires_monthly_stats.csv` | 8 KB |
| `noaa_wildfires_variabledescrip.csv` | 5 KB |
| `state_abbreviation_to_state.json` | 1 KB |
| `usa.gpkg` | 16972 KB |
| `wildfire_total_fires_p45_54.csv` | 1 KB |

</details>

### kramabench/biomedical（9 题，8 个数据文件）

| 题号 | 类型 | 题面 |
|---|---|---|
| `biomedical-hard-1` | numeric_exact | What is the Spearman correlation between the abundance of the protein PLK1 and the abundance of CHEK2-S163 in… |
| `biomedical-easy-2` | numeric_exact | What is the average age of patients with serous tumor samples analyzed in the study? |
| `biomedical-hard-3` | numeric_exact | What is the age of the patient with the lowest APP-Z score? |
| `biomedical-hard-4` | list_exact | What are the histological grades of tumors for which the peptide HPKPEVLGSSADGALLVSLDGLR was found? |
| `biomedical-hard-5` | numeric_exact | What is the median number of variants per Mbp for the serous tumor samples in the study? Round the result to … |
| `biomedical-easy-6` | string_exact | What the most common histology grade (i.e., FIGO_stage) of the samples taken amongst patients in the study th… |
| `biomedical-hard-7` | numeric_exact | How many are the significant genes by acetylproteomics? |
| `biomedical-hard-8` | list_exact | Which protein sites are found to be hyperactivated in CNV-high endometroid samples and are targeted by FDA-ap… |
| `biomedical-easy-9` | numeric_exact | What is the difference between the average false discovery rate (FDR) in CBX3 genes and the average FDR for t… |

<details><summary>数据文件</summary>

| 文件 | 大小 |
|---|---:|
| `1-s2.0-S0092867420301070-mmc1.xlsx` | 191 KB |
| `1-s2.0-S0092867420301070-mmc2.xlsx` | 72217 KB |
| `1-s2.0-S0092867420301070-mmc3.xlsx` | 141 KB |
| `1-s2.0-S0092867420301070-mmc4.xlsx` | 44 KB |
| `1-s2.0-S0092867420301070-mmc5.xlsx` | 1116 KB |
| `1-s2.0-S0092867420301070-mmc6.xlsx` | 13722 KB |
| `1-s2.0-S0092867420301070-mmc7.xlsx` | 125 KB |
| `hyperactivated.csv` | 2 KB |

</details>

### bi-bench/151159190（3 题，8 个数据文件）

| 题号 | 类型 | 题面 |
|---|---|---|
| `151159190-1` | table | What are the sales amount for each brand, product category, and product subcategory, all by their names? |
| `151159190-2` | table | What are the sales amount by yearly income? |
| `151159190-3` | table | What are the sales amount by promotion types and names for all promotion types being 'No Discount'? |

<details><summary>数据文件</summary>

| 文件 | 大小 |
|---|---:|
| `retail_dw_test vbi_dimcustomer.csv` | 1293 KB |
| `retail_dw_test vbi_dimgeography_customer.csv` | 25 KB |
| `retail_dw_test vbi_dimgeography_store.csv` | 9 KB |
| `retail_dw_test vbi_dimproduct.csv` | 347 KB |
| `retail_dw_test vbi_dimpromotion.csv` | 4 KB |
| `retail_dw_test vbi_dimsalesterritory.csv` | 30 KB |
| `retail_dw_test vbi_dimstore.csv` | 10 KB |
| `retail_dw_test vbi_factonlinesales.csv` | 20740 KB |

</details>

### bi-bench/101102807（1 题，6 个数据文件）

| 题号 | 类型 | 题面 |
|---|---|---|
| `101102807` | table | What is the profit margin (sum of profit margin divided by sum of norm sales amount) in percentage, grouped b… |

<details><summary>数据文件</summary>

| 文件 | 大小 |
|---|---:|
| `Profit Target.csv` | 0 KB |
| `sales customers.csv` | 2 KB |
| `sales date.csv` | 79 KB |
| `sales markets.csv` | 0 KB |
| `sales products.csv` | 7 KB |
| `sales transactions.csv` | 13050 KB |

</details>

合计 **156 题**。

## 3. 其余单元的题单

未列出的单元按同样方式查：

```powershell
python -c "import json;[print(json.loads(l)['uid'], json.loads(l)['question'][:80]) for l in open(r'_artifacts\OntologyBench-Data\downstream\questions.jsonl',encoding='utf-8-sig') if json.loads(l)['unit']=='<unit>']"
```

金标在 `gt`（KramaBench）或 `gt_tables`（FDA/BI）字段；判分排除表见
`_artifacts/OntologyBench-Data/evaluation/scoring_exclusions.json`。

