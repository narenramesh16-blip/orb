"""ULTIMATE DAY TRADING · Standalone Streamlit ORB scanner."""
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime, time as clock, timedelta, timezone
import io
import json
import math
import re
import threading
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

import streamlit as st

IST = timezone(timedelta(hours=5, minutes=30))
CASH = "https://api.indstocks.com"
STREAM = "wss://ws-prices.indstocks.com/api/v1/ws/prices"
SYMBOL = re.compile(r"[A-Z0-9][A-Z0-9&_.-]{0,39}\Z")
MAX_WATCH = 750
CANDLE_SECONDS = 180
WINDOW_SECONDS = 3 * CANDLE_SECONDS
BUNDLED = [('ADANIENT', 'Metals & Mining'), ('ADANIPORTS', 'Services'), ('APOLLOHOSP', 'Healthcare'), ('ASIANPAINT', 'Consumer Durables'), ('AXISBANK', 'Financial Services'), ('BSE', 'Financial Services'), ('BAJAJ-AUTO', 'Automobile and Auto Components'), ('BAJFINANCE', 'Financial Services'), ('BAJAJFINSV', 'Financial Services'), ('BEL', 'Capital Goods'), ('BHARTIARTL', 'Telecommunication'), ('CIPLA', 'Healthcare'), ('COALINDIA', 'Oil Gas & Consumable Fuels'), ('DRREDDY', 'Healthcare'), ('EICHERMOT', 'Automobile and Auto Components'), ('ETERNAL', 'Consumer Services'), ('GRASIM', 'Construction Materials'), ('HCLTECH', 'Information Technology'), ('HDFCBANK', 'Financial Services'), ('HDFCLIFE', 'Financial Services'), ('HINDALCO', 'Metals & Mining'), ('HINDUNILVR', 'Fast Moving Consumer Goods'), ('ICICIBANK', 'Financial Services'), ('ITC', 'Fast Moving Consumer Goods'), ('INFY', 'Information Technology'), ('INDIGO', 'Services'), ('JSWSTEEL', 'Metals & Mining'), ('JIOFIN', 'Financial Services'), ('KOTAKBANK', 'Financial Services'), ('LT', 'Construction'), ('M&M', 'Automobile and Auto Components'), ('MARUTI', 'Automobile and Auto Components'), ('MAXHEALTH', 'Healthcare'), ('NTPC', 'Power'), ('NESTLEIND', 'Fast Moving Consumer Goods'), ('ONGC', 'Oil Gas & Consumable Fuels'), ('POWERGRID', 'Power'), ('RELIANCE', 'Oil Gas & Consumable Fuels'), ('SBILIFE', 'Financial Services'), ('SHRIRAMFIN', 'Financial Services'), ('SBIN', 'Financial Services'), ('SUNPHARMA', 'Healthcare'), ('TCS', 'Information Technology'), ('TATACONSUM', 'Fast Moving Consumer Goods'), ('TMPV', 'Automobile and Auto Components'), ('TATASTEEL', 'Metals & Mining'), ('TECHM', 'Information Technology'), ('TITAN', 'Consumer Durables'), ('TRENT', 'Consumer Services'), ('ULTRACEMCO', 'Construction Materials'), ('ABB', 'Capital Goods'), ('ADANIENSOL', 'Power'), ('ADANIGREEN', 'Power'), ('ADANIPOWER', 'Power'), ('AMBUJACEM', 'Construction Materials'), ('DMART', 'Consumer Services'), ('BAJAJHLDNG', 'Financial Services'), ('BANKBARODA', 'Financial Services'), ('BPCL', 'Oil Gas & Consumable Fuels'), ('BOSCHLTD', 'Automobile and Auto Components'), ('BRITANNIA', 'Fast Moving Consumer Goods'), ('CGPOWER', 'Capital Goods'), ('CANBK', 'Financial Services'), ('CHOLAFIN', 'Financial Services'), ('CUMMINSIND', 'Capital Goods'), ('DLF', 'Realty'), ('DIVISLAB', 'Healthcare'), ('GAIL', 'Oil Gas & Consumable Fuels'), ('GODREJCP', 'Fast Moving Consumer Goods'), ('HDFCAMC', 'Financial Services'), ('HAL', 'Capital Goods'), ('HINDZINC', 'Metals & Mining'), ('POWERINDIA', 'Capital Goods'), ('HYUNDAI', 'Automobile and Auto Components'), ('IOC', 'Oil Gas & Consumable Fuels'), ('IRFC', 'Financial Services'), ('JINDALSTEL', 'Metals & Mining'), ('LTM', 'Information Technology'), ('MAZDOCK', 'Capital Goods'), ('MUTHOOTFIN', 'Financial Services'), ('PIDILITIND', 'Chemicals'), ('POLYCAB', 'Capital Goods'), ('PFC', 'Financial Services'), ('PNB', 'Financial Services'), ('MOTHERSON', 'Automobile and Auto Components'), ('ENRIN', 'Capital Goods'), ('SIEMENS', 'Capital Goods'), ('SOLARINDS', 'Chemicals'), ('TVSMOTOR', 'Automobile and Auto Components'), ('TATACAP', 'Financial Services'), ('TMCV', 'Capital Goods'), ('TATAPOWER', 'Power'), ('TORNTPHARM', 'Healthcare'), ('UNIONBANK', 'Financial Services'), ('VBL', 'Fast Moving Consumer Goods'), ('VAML', 'Metals & Mining'), ('VEDL', 'Metals & Mining'), ('IDEA', 'Telecommunication'), ('WIPRO', 'Information Technology'), ('ZYDUSLIFE', 'Healthcare'), ('360ONE', 'Financial Services'), ('ACC', 'Construction Materials'), ('ACMESOLAR', 'Power'), ('AIAENG', 'Capital Goods'), ('APLAPOLLO', 'Capital Goods'), ('AUBANK', 'Financial Services'), ('AWL', 'Fast Moving Consumer Goods'), ('AADHARHFC', 'Financial Services'), ('AARTIIND', 'Chemicals'), ('AAVAS', 'Financial Services'), ('ABBOTINDIA', 'Healthcare'), ('ACE', 'Capital Goods'), ('ACUTAAS', 'Healthcare'), ('ATGL', 'Oil Gas & Consumable Fuels'), ('ABCAPITAL', 'Financial Services'), ('ABREL', 'Realty'), ('ABSLAMC', 'Financial Services'), ('CPPLUS', 'Capital Goods'), ('AEGISLOG', 'Oil Gas & Consumable Fuels'), ('AEGISVOPAK', 'Oil Gas & Consumable Fuels'), ('AETHER', 'Chemicals'), ('AFCONS', 'Construction'), ('AFFLE', 'Information Technology'), ('AJANTPHARM', 'Healthcare'), ('ALKEM', 'Healthcare'), ('ABDL', 'Fast Moving Consumer Goods'), ('ARE&M', 'Automobile and Auto Components'), ('AMBER', 'Consumer Durables'), ('ANANDRATHI', 'Financial Services'), ('ANANTRAJ', 'Realty'), ('ANGELONE', 'Financial Services'), ('ANTHEM', 'Healthcare'), ('ANURAS', 'Chemicals'), ('APARINDS', 'Capital Goods'), ('APOLLOTYRE', 'Automobile and Auto Components'), ('APTUS', 'Financial Services'), ('ASAHIINDIA', 'Automobile and Auto Components'), ('ASHOKLEY', 'Capital Goods'), ('ASTERDM', 'Healthcare'), ('ASTRAL', 'Capital Goods'), ('ATHERENERG', 'Automobile and Auto Components'), ('ATUL', 'Chemicals'), ('AUROPHARMA', 'Healthcare'), ('AIIL', 'Financial Services'), ('AVANTIFEED', 'Fast Moving Consumer Goods'), ('AZAD', 'Capital Goods'), ('BEML', 'Capital Goods'), ('BLS', 'Consumer Services'), ('BAGMANE', 'Realty'), ('BAJAJHFL', 'Financial Services'), ('BALKRISIND', 'Automobile and Auto Components'), ('BALRAMCHIN', 'Fast Moving Consumer Goods'), ('BANDHANBNK', 'Financial Services'), ('BANKINDIA', 'Financial Services'), ('MAHABANK', 'Financial Services'), ('BATAINDIA', 'Consumer Durables'), ('BELRISE', 'Automobile and Auto Components'), ('BERGEPAINT', 'Consumer Durables'), ('BHARATCOAL', 'Oil Gas & Consumable Fuels'), ('BDL', 'Capital Goods'), ('BHARATFORG', 'Automobile and Auto Components'), ('BHEL', 'Capital Goods'), ('BHARTIHEXA', 'Telecommunication'), ('GROWW', 'Financial Services'), ('BIOCON', 'Healthcare'), ('BSOFT', 'Information Technology'), ('BBOX', 'Information Technology'), ('BLUESTARCO', 'Consumer Durables'), ('FIRSTCRY', 'Consumer Services'), ('BRIGADE', 'Realty'), ('BIRET', 'Realty'), ('CCL', 'Fast Moving Consumer Goods'), ('CESC', 'Power'), ('CIEINDIA', 'Automobile and Auto Components'), ('CRISIL', 'Financial Services'), ('CANFINHOME', 'Financial Services'), ('CANHLIFE', 'Financial Services'), ('CAPLIPOINT', 'Healthcare'), ('CGCL', 'Financial Services'), ('CARBORUNIV', 'Capital Goods'), ('CARTRADE', 'Consumer Services'), ('CASTROLIND', 'Oil Gas & Consumable Fuels'), ('CEATLTD', 'Automobile and Auto Components'), ('CEMPRO', 'Construction'), ('CENTRALBK', 'Financial Services'), ('CDSL', 'Financial Services'), ('CMPDI', 'Services'), ('CHAMBLFERT', 'Chemicals'), ('CHENNPETRO', 'Oil Gas & Consumable Fuels'), ('CHOICEIN', 'Financial Services'), ('CHOLAHLDNG', 'Financial Services'), ('CUB', 'Financial Services'), ('CLEANMAX', 'Power'), ('CLEAN', 'Chemicals'), ('COCHINSHIP', 'Capital Goods'), ('COFORGE', 'Information Technology'), ('COHANCE', 'Healthcare'), ('COLPAL', 'Fast Moving Consumer Goods'), ('CAMS', 'Financial Services'), ('CONCORDBIO', 'Healthcare'), ('CONCOR', 'Services'), ('COROMANDEL', 'Chemicals'), ('CRAFTSMAN', 'Automobile and Auto Components'), ('CREDITACC', 'Financial Services'), ('CROMPTON', 'Consumer Durables'), ('CUPID', 'Fast Moving Consumer Goods'), ('CYIENT', 'Information Technology'), ('DOMS', 'Fast Moving Consumer Goods'), ('DABUR', 'Fast Moving Consumer Goods'), ('DALBHARAT', 'Construction Materials'), ('DATAPATTNS', 'Capital Goods'), ('DEEPAKFERT', 'Chemicals'), ('DEEPAKNTR', 'Chemicals'), ('DELHIVERY', 'Services'), ('DEVYANI', 'Consumer Services'), ('DIXON', 'Consumer Durables'), ('LALPATHLAB', 'Healthcare'), ('EIDPARRY', 'Fast Moving Consumer Goods'), ('EIHOTEL', 'Consumer Services'), ('EMBASSY', 'Realty'), ('ELECON', 'Capital Goods'), ('ELGIEQUIP', 'Capital Goods'), ('EMAMILTD', 'Fast Moving Consumer Goods'), ('EMCURE', 'Healthcare'), ('EMMVEE', 'Capital Goods'), ('ENDURANCE', 'Automobile and Auto Components'), ('ENGINERSIN', 'Construction'), ('ESCORTS', 'Capital Goods'), ('EXIDEIND', 'Automobile and Auto Components'), ('NYKAA', 'Consumer Services'), ('FEDERALBNK', 'Financial Services'), ('FACT', 'Chemicals'), ('FINCABLES', 'Capital Goods'), ('FSL', 'Services'), ('FIVESTAR', 'Financial Services'), ('FORCEMOT', 'Automobile and Auto Components'), ('FORTIS', 'Healthcare'), ('FRACTAL', 'Information Technology'), ('GVT&D', 'Capital Goods'), ('GMRAIRPORT', 'Services'), ('GABRIEL', 'Automobile and Auto Components'), ('GALLANTT', 'Capital Goods'), ('GRSE', 'Capital Goods'), ('GICRE', 'Financial Services'), ('GILLETTE', 'Fast Moving Consumer Goods'), ('GLAND', 'Healthcare'), ('GLAXO', 'Healthcare'), ('GLENMARK', 'Healthcare'), ('MEDANTA', 'Healthcare'), ('GPIL', 'Capital Goods'), ('GODFRYPHLP', 'Fast Moving Consumer Goods'), ('GODREJIND', 'Diversified'), ('GODREJPROP', 'Realty'), ('GRANULES', 'Healthcare'), ('GRAPHITE', 'Capital Goods'), ('GRAVITA', 'Metals & Mining'), ('GESHIP', 'Services'), ('FLUOROCHEM', 'Chemicals'), ('GMDCLTD', 'Metals & Mining'), ('HBLENGINE', 'Capital Goods'), ('HDBFS', 'Financial Services'), ('HEGAM', 'Capital Goods'), ('HEGRAPHITE', 'Capital Goods'), ('HFCL', 'Telecommunication'), ('HAVELLS', 'Consumer Durables'), ('HEROMOTOCO', 'Automobile and Auto Components'), ('HEXT', 'Information Technology'), ('HSCL', 'Chemicals'), ('HINDCOPPER', 'Metals & Mining'), ('HINDPETRO', 'Oil Gas & Consumable Fuels'), ('HOMEFIRST', 'Financial Services'), ('HONASA', 'Fast Moving Consumer Goods'), ('HONAUT', 'Capital Goods'), ('HUDCO', 'Financial Services'), ('ICICILIFE', 'Financial Services'), ('ICICIGI', 'Financial Services'), ('ICICIAMC', 'Financial Services'), ('IDBI', 'Financial Services'), ('IDFCFIRSTB', 'Financial Services'), ('IFCI', 'Financial Services'), ('IIFL', 'Financial Services'), ('INOXINDIA', 'Capital Goods'), ('IRB', 'Construction'), ('IRCON', 'Construction'), ('ITCHOTELS', 'Consumer Services'), ('ITI', 'Telecommunication'), ('INDIACEM', 'Construction Materials'), ('INDIAMART', 'Consumer Services'), ('INDIANB', 'Financial Services'), ('IEX', 'Financial Services'), ('INDHOTEL', 'Consumer Services'), ('IOB', 'Financial Services'), ('IRCTC', 'Consumer Services'), ('IREDA', 'Financial Services'), ('IGL', 'Oil Gas & Consumable Fuels'), ('INDUSTOWER', 'Telecommunication'), ('INDUSINDBK', 'Financial Services'), ('NAUKRI', 'Consumer Services'), ('INOXWIND', 'Capital Goods'), ('INTELLECT', 'Information Technology'), ('IGIL', 'Services'), ('IKS', 'Information Technology'), ('IPCALAB', 'Healthcare'), ('JKCEMENT', 'Construction Materials'), ('JBMA', 'Automobile and Auto Components'), ('JKTYRE', 'Automobile and Auto Components'), ('JMFINANCIL', 'Financial Services'), ('JSWCEMENT', 'Construction Materials'), ('JSWENERGY', 'Power'), ('JSWINFRA', 'Services'), ('JAINREC', 'Metals & Mining'), ('JPPOWER', 'Power'), ('J&KBANK', 'Financial Services'), ('JINDALSAW', 'Capital Goods'), ('JSL', 'Metals & Mining'), ('JUBLFOOD', 'Consumer Services'), ('JUBLINGREA', 'Chemicals'), ('JWL', 'Capital Goods'), ('JYOTICNC', 'Capital Goods'), ('KPRMILL', 'Textiles'), ('KEI', 'Capital Goods'), ('KPITTECH', 'Information Technology'), ('KSB', 'Capital Goods'), ('KAJARIACER', 'Consumer Durables'), ('KPIL', 'Construction'), ('KALYANKJIL', 'Consumer Durables'), ('KARURVYSYA', 'Financial Services'), ('KAYNES', 'Capital Goods'), ('KEC', 'Construction'), ('KFINTECH', 'Financial Services'), ('KIRLOSBROS', 'Capital Goods'), ('KIRLOSENG', 'Capital Goods'), ('KIMS', 'Healthcare'), ('LTF', 'Financial Services'), ('LTTS', 'Information Technology'), ('LGEINDIA', 'Consumer Durables'), ('LICHSGFIN', 'Financial Services'), ('LTFOODS', 'Fast Moving Consumer Goods'), ('LAURUSLABS', 'Healthcare'), ('LEMONTREE', 'Consumer Services'), ('LENSKART', 'Consumer Services'), ('LICI', 'Financial Services'), ('LINDEINDIA', 'Chemicals'), ('LLOYDSME', 'Metals & Mining'), ('LODHA', 'Realty'), ('LUPIN', 'Healthcare'), ('MMTC', 'Services'), ('MRF', 'Automobile and Auto Components'), ('MTARTECH', 'Capital Goods'), ('MGL', 'Oil Gas & Consumable Fuels'), ('M&MFIN', 'Financial Services'), ('MANAPPURAM', 'Financial Services'), ('MRPL', 'Oil Gas & Consumable Fuels'), ('MANKIND', 'Healthcare'), ('MARICO', 'Fast Moving Consumer Goods'), ('MFSL', 'Financial Services'), ('MEESHO', 'Consumer Services'), ('MINDACORP', 'Automobile and Auto Components'), ('MSUMI', 'Automobile and Auto Components'), ('MOTILALOFS', 'Financial Services'), ('MPHASIS', 'Information Technology'), ('MCX', 'Financial Services'), ('NATCOPHARM', 'Healthcare'), ('NBCC', 'Construction'), ('NCC', 'Construction'), ('NHPC', 'Power'), ('NLCINDIA', 'Power'), ('NMDC', 'Metals & Mining'), ('NSLNISP', 'Metals & Mining'), ('NTPCGREEN', 'Power'), ('NH', 'Healthcare'), ('NATIONALUM', 'Metals & Mining'), ('NAVA', 'Power'), ('NAVINFLUOR', 'Chemicals'), ('NETWEB', 'Information Technology'), ('NEULANDLAB', 'Healthcare'), ('NAM-INDIA', 'Financial Services'), ('NUVAMA', 'Financial Services'), ('NUVOCO', 'Construction Materials'), ('OBEROIRLTY', 'Realty'), ('OIL', 'Oil Gas & Consumable Fuels'), ('OLAELEC', 'Automobile and Auto Components'), ('OLECTRA', 'Automobile and Auto Components'), ('PAYTM', 'Financial Services'), ('ONESOURCE', 'Healthcare'), ('OFSS', 'Information Technology'), ('POLICYBZR', 'Financial Services'), ('PCBL', 'Chemicals'), ('PGEL', 'Consumer Durables'), ('PIIND', 'Chemicals'), ('PNBHOUSING', 'Financial Services'), ('PTCIL', 'Capital Goods'), ('PVRINOX', 'Media Entertainment & Publication'), ('PAGEIND', 'Textiles'), ('PARADEEP', 'Chemicals'), ('PATANJALI', 'Fast Moving Consumer Goods'), ('PERSISTENT', 'Information Technology'), ('PETRONET', 'Oil Gas & Consumable Fuels'), ('PHOENIXLTD', 'Realty'), ('PWL', 'Consumer Services'), ('PINELABS', 'Financial Services'), ('PIRAMALFIN', 'Financial Services'), ('PPLPHARMA', 'Healthcare'), ('POLYMED', 'Healthcare'), ('POONAWALLA', 'Financial Services'), ('PREMIERENE', 'Capital Goods'), ('PRESTIGE', 'Realty'), ('PFOCUS', 'Media Entertainment & Publication'), ('PRIVISCL', 'Chemicals'), ('RRKABEL', 'Capital Goods'), ('RBLBANK', 'Financial Services'), ('RECLTD', 'Financial Services'), ('RHIM', 'Capital Goods'), ('RITES', 'Construction'), ('RADICO', 'Fast Moving Consumer Goods'), ('RVNL', 'Construction'), ('RAILTEL', 'Telecommunication'), ('RAINBOW', 'Healthcare'), ('RKFORGE', 'Automobile and Auto Components'), ('REDINGTON', 'Services'), ('RPOWER', 'Power'), ('RUBICON', 'Healthcare'), ('SBICARD', 'Financial Services'), ('SJVN', 'Power'), ('SHRIPISTON', 'Automobile and Auto Components'), ('SRF', 'Chemicals'), ('SAGILITY', 'Information Technology'), ('SAILIFE', 'Healthcare'), ('SAMMAANCAP', 'Financial Services'), ('SANSERA', 'Automobile and Auto Components'), ('SARDAEN', 'Metals & Mining'), ('SCHAEFFLER', 'Automobile and Auto Components'), ('SCHNEIDER', 'Capital Goods'), ('SCI', 'Services'), ('SHREECEM', 'Construction Materials'), ('SHYAMMETL', 'Capital Goods'), ('SIGNATURE', 'Realty'), ('SOBHA', 'Realty'), ('SONACOMS', 'Automobile and Auto Components'), ('STARHEALTH', 'Financial Services'), ('SAIL', 'Metals & Mining'), ('STLTECH', 'Telecommunication'), ('SUMICHEM', 'Chemicals'), ('SUNTV', 'Media Entertainment & Publication'), ('SUNDARMFIN', 'Financial Services'), ('SUPREMEIND', 'Capital Goods'), ('SUZLON', 'Capital Goods'), ('SWANCORP', 'Chemicals'), ('SWIGGY', 'Consumer Services'), ('SYNGENE', 'Healthcare'), ('SYRMA', 'Capital Goods'), ('TBOTEK', 'Consumer Services'), ('TDPOWERSYS', 'Capital Goods'), ('TATACHEM', 'Chemicals'), ('TATACOMM', 'Telecommunication'), ('TATAELXSI', 'Information Technology'), ('TATAINVEST', 'Financial Services'), ('TATATECH', 'Information Technology'), ('TTML', 'Telecommunication'), ('TECHNOE', 'Construction'), ('TEGA', 'Capital Goods'), ('TEJASNET', 'Telecommunication'), ('TENNIND', 'Automobile and Auto Components'), ('THANGAMAYL', 'Consumer Durables'), ('NIACL', 'Financial Services'), ('RAMCOCEM', 'Construction Materials'), ('THERMAX', 'Capital Goods'), ('TIMKEN', 'Capital Goods'), ('TITAGARH', 'Capital Goods'), ('TORNTPOWER', 'Power'), ('TARIL', 'Capital Goods'), ('TRIDENT', 'Textiles'), ('TRITURBINE', 'Capital Goods'), ('TIINDIA', 'Automobile and Auto Components'), ('UCOBANK', 'Financial Services'), ('UNOMINDA', 'Automobile and Auto Components'), ('UPL', 'Chemicals'), ('UTIAMC', 'Financial Services'), ('UBL', 'Fast Moving Consumer Goods'), ('UNITDSPR', 'Fast Moving Consumer Goods'), ('URBANCO', 'Consumer Services'), ('USHAMART', 'Capital Goods'), ('VTL', 'Textiles'), ('VISL', 'Metals & Mining'), ('VOGL', 'Oil Gas & Consumable Fuels'), ('VEDPOWER', 'Power'), ('VIJAYA', 'Healthcare'), ('VMM', 'Consumer Services'), ('VOLTAS', 'Consumer Durables'), ('WAAREEENER', 'Capital Goods'), ('WELCORP', 'Capital Goods'), ('WELSPUNLIV', 'Textiles'), ('WHIRLPOOL', 'Consumer Durables'), ('WOCKPHARMA', 'Healthcare'), ('YESBANK', 'Financial Services'), ('ZFCVINDIA', 'Automobile and Auto Components'), ('ZEEL', 'Media Entertainment & Publication'), ('ZENTEC', 'Capital Goods'), ('ZENSARTECH', 'Information Technology'), ('ZYDUSWELL', 'Fast Moving Consumer Goods'), ('ECLERX', 'Services')]
PRESETS = {'50': ['ADANIENT', 'ADANIPORTS', 'APOLLOHOSP', 'ASIANPAINT', 'AXISBANK', 'BSE', 'BAJAJ-AUTO', 'BAJFINANCE', 'BAJAJFINSV', 'BEL', 'BHARTIARTL', 'CIPLA', 'COALINDIA', 'DRREDDY', 'EICHERMOT', 'ETERNAL', 'GRASIM', 'HCLTECH', 'HDFCBANK', 'HDFCLIFE', 'HINDALCO', 'HINDUNILVR', 'ICICIBANK', 'ITC', 'INFY', 'INDIGO', 'JSWSTEEL', 'JIOFIN', 'KOTAKBANK', 'LT', 'M&M', 'MARUTI', 'MAXHEALTH', 'NTPC', 'NESTLEIND', 'ONGC', 'POWERGRID', 'RELIANCE', 'SBILIFE', 'SHRIRAMFIN', 'SBIN', 'SUNPHARMA', 'TCS', 'TATACONSUM', 'TMPV', 'TATASTEEL', 'TECHM', 'TITAN', 'TRENT', 'ULTRACEMCO'], '100': ['ABB', 'ADANIENSOL', 'ADANIENT', 'ADANIGREEN', 'ADANIPORTS', 'ADANIPOWER', 'AMBUJACEM', 'APOLLOHOSP', 'ASIANPAINT', 'DMART', 'AXISBANK', 'BSE', 'BAJAJ-AUTO', 'BAJFINANCE', 'BAJAJFINSV', 'BAJAJHLDNG', 'BANKBARODA', 'BEL', 'BPCL', 'BHARTIARTL', 'BOSCHLTD', 'BRITANNIA', 'CGPOWER', 'CANBK', 'CHOLAFIN', 'CIPLA', 'COALINDIA', 'CUMMINSIND', 'DLF', 'DIVISLAB', 'DRREDDY', 'EICHERMOT', 'ETERNAL', 'GAIL', 'GODREJCP', 'GRASIM', 'HCLTECH', 'HDFCAMC', 'HDFCBANK', 'HDFCLIFE', 'HINDALCO', 'HAL', 'HINDUNILVR', 'HINDZINC', 'POWERINDIA', 'HYUNDAI', 'ICICIBANK', 'ITC', 'IOC', 'IRFC', 'INFY', 'INDIGO', 'JSWSTEEL', 'JINDALSTEL', 'JIOFIN', 'KOTAKBANK', 'LTM', 'LT', 'M&M', 'MARUTI', 'MAXHEALTH', 'MAZDOCK', 'MUTHOOTFIN', 'NTPC', 'NESTLEIND', 'ONGC', 'PIDILITIND', 'POLYCAB', 'PFC', 'POWERGRID', 'PNB', 'RELIANCE', 'SBILIFE', 'MOTHERSON', 'SHRIRAMFIN', 'ENRIN', 'SIEMENS', 'SOLARINDS', 'SBIN', 'SUNPHARMA', 'TVSMOTOR', 'TATACAP', 'TCS', 'TATACONSUM', 'TMCV', 'TMPV', 'TATAPOWER', 'TATASTEEL', 'TECHM', 'TITAN', 'TORNTPHARM', 'TRENT', 'ULTRACEMCO', 'UNIONBANK', 'VBL', 'VAML', 'VEDL', 'IDEA', 'WIPRO', 'ZYDUSLIFE'], '500': ['360ONE', 'ABB', 'ACC', 'ACMESOLAR', 'AIAENG', 'APLAPOLLO', 'AUBANK', 'AWL', 'AADHARHFC', 'AARTIIND', 'AAVAS', 'ABBOTINDIA', 'ACE', 'ACUTAAS', 'ADANIENSOL', 'ADANIENT', 'ADANIGREEN', 'ADANIPORTS', 'ADANIPOWER', 'ATGL', 'ABCAPITAL', 'ABREL', 'ABSLAMC', 'CPPLUS', 'AEGISLOG', 'AEGISVOPAK', 'AETHER', 'AFCONS', 'AFFLE', 'AJANTPHARM', 'ALKEM', 'ABDL', 'ARE&M', 'AMBER', 'AMBUJACEM', 'ANANDRATHI', 'ANANTRAJ', 'ANGELONE', 'ANTHEM', 'ANURAS', 'APARINDS', 'APOLLOHOSP', 'APOLLOTYRE', 'APTUS', 'ASAHIINDIA', 'ASHOKLEY', 'ASIANPAINT', 'ASTERDM', 'ASTRAL', 'ATHERENERG', 'ATUL', 'AUROPHARMA', 'AIIL', 'AVANTIFEED', 'DMART', 'AXISBANK', 'AZAD', 'BEML', 'BLS', 'BSE', 'BAGMANE', 'BAJAJ-AUTO', 'BAJFINANCE', 'BAJAJFINSV', 'BAJAJHLDNG', 'BAJAJHFL', 'BALKRISIND', 'BALRAMCHIN', 'BANDHANBNK', 'BANKBARODA', 'BANKINDIA', 'MAHABANK', 'BATAINDIA', 'BELRISE', 'BERGEPAINT', 'BHARATCOAL', 'BDL', 'BEL', 'BHARATFORG', 'BHEL', 'BPCL', 'BHARTIARTL', 'BHARTIHEXA', 'GROWW', 'BIOCON', 'BSOFT', 'BBOX', 'BLUESTARCO', 'BOSCHLTD', 'FIRSTCRY', 'BRIGADE', 'BRITANNIA', 'BIRET', 'CCL', 'CESC', 'CGPOWER', 'CIEINDIA', 'CRISIL', 'CANFINHOME', 'CANBK', 'CANHLIFE', 'CAPLIPOINT', 'CGCL', 'CARBORUNIV', 'CARTRADE', 'CASTROLIND', 'CEATLTD', 'CEMPRO', 'CENTRALBK', 'CDSL', 'CMPDI', 'CHAMBLFERT', 'CHENNPETRO', 'CHOICEIN', 'CHOLAHLDNG', 'CHOLAFIN', 'CIPLA', 'CUB', 'CLEANMAX', 'CLEAN', 'COALINDIA', 'COCHINSHIP', 'COFORGE', 'COHANCE', 'COLPAL', 'CAMS', 'CONCORDBIO', 'CONCOR', 'COROMANDEL', 'CRAFTSMAN', 'CREDITACC', 'CROMPTON', 'CUMMINSIND', 'CUPID', 'CYIENT', 'DLF', 'DOMS', 'DABUR', 'DALBHARAT', 'DATAPATTNS', 'DEEPAKFERT', 'DEEPAKNTR', 'DELHIVERY', 'DEVYANI', 'DIVISLAB', 'DIXON', 'LALPATHLAB', 'DRREDDY', 'EIDPARRY', 'EIHOTEL', 'EMBASSY', 'EICHERMOT', 'ELECON', 'ELGIEQUIP', 'EMAMILTD', 'EMCURE', 'EMMVEE', 'ENDURANCE', 'ENGINERSIN', 'ESCORTS', 'ETERNAL', 'EXIDEIND', 'NYKAA', 'FEDERALBNK', 'FACT', 'FINCABLES', 'FSL', 'FIVESTAR', 'FORCEMOT', 'FORTIS', 'FRACTAL', 'GAIL', 'GVT&D', 'GMRAIRPORT', 'GABRIEL', 'GALLANTT', 'GRSE', 'GICRE', 'GILLETTE', 'GLAND', 'GLAXO', 'GLENMARK', 'MEDANTA', 'GPIL', 'GODFRYPHLP', 'GODREJCP', 'GODREJIND', 'GODREJPROP', 'GRANULES', 'GRAPHITE', 'GRASIM', 'GRAVITA', 'GESHIP', 'FLUOROCHEM', 'GMDCLTD', 'HBLENGINE', 'HCLTECH', 'HDBFS', 'HDFCAMC', 'HDFCBANK', 'HDFCLIFE', 'HEGAM', 'HEGRAPHITE', 'HFCL', 'HAVELLS', 'HEROMOTOCO', 'HEXT', 'HSCL', 'HINDALCO', 'HAL', 'HINDCOPPER', 'HINDPETRO', 'HINDUNILVR', 'HINDZINC', 'POWERINDIA', 'HOMEFIRST', 'HONASA', 'HONAUT', 'HUDCO', 'HYUNDAI', 'ICICIBANK', 'ICICILIFE', 'ICICIGI', 'ICICIAMC', 'IDBI', 'IDFCFIRSTB', 'IFCI', 'IIFL', 'INOXINDIA', 'IRB', 'IRCON', 'ITCHOTELS', 'ITC', 'ITI', 'INDIACEM', 'INDIAMART', 'INDIANB', 'IEX', 'INDHOTEL', 'IOC', 'IOB', 'IRCTC', 'IRFC', 'IREDA', 'IGL', 'INDUSTOWER', 'INDUSINDBK', 'NAUKRI', 'INFY', 'INOXWIND', 'INTELLECT', 'INDIGO', 'IGIL', 'IKS', 'IPCALAB', 'JKCEMENT', 'JBMA', 'JKTYRE', 'JMFINANCIL', 'JSWCEMENT', 'JSWENERGY', 'JSWINFRA', 'JSWSTEEL', 'JAINREC', 'JPPOWER', 'J&KBANK', 'JINDALSAW', 'JSL', 'JINDALSTEL', 'JIOFIN', 'JUBLFOOD', 'JUBLINGREA', 'JWL', 'JYOTICNC', 'KPRMILL', 'KEI', 'KPITTECH', 'KSB', 'KAJARIACER', 'KPIL', 'KALYANKJIL', 'KARURVYSYA', 'KAYNES', 'KEC', 'KFINTECH', 'KIRLOSBROS', 'KIRLOSENG', 'KOTAKBANK', 'KIMS', 'LTF', 'LTTS', 'LGEINDIA', 'LICHSGFIN', 'LTFOODS', 'LTM', 'LT', 'LAURUSLABS', 'LEMONTREE', 'LENSKART', 'LICI', 'LINDEINDIA', 'LLOYDSME', 'LODHA', 'LUPIN', 'MMTC', 'MRF', 'MTARTECH', 'MGL', 'M&MFIN', 'M&M', 'MANAPPURAM', 'MRPL', 'MANKIND', 'MARICO', 'MARUTI', 'MFSL', 'MAXHEALTH', 'MAZDOCK', 'MEESHO', 'MINDACORP', 'MSUMI', 'MOTILALOFS', 'MPHASIS', 'MCX', 'MUTHOOTFIN', 'NATCOPHARM', 'NBCC', 'NCC', 'NHPC', 'NLCINDIA', 'NMDC', 'NSLNISP', 'NTPCGREEN', 'NTPC', 'NH', 'NATIONALUM', 'NAVA', 'NAVINFLUOR', 'NESTLEIND', 'NETWEB', 'NEULANDLAB', 'NAM-INDIA', 'NUVAMA', 'NUVOCO', 'OBEROIRLTY', 'ONGC', 'OIL', 'OLAELEC', 'OLECTRA', 'PAYTM', 'ONESOURCE', 'OFSS', 'POLICYBZR', 'PCBL', 'PGEL', 'PIIND', 'PNBHOUSING', 'PTCIL', 'PVRINOX', 'PAGEIND', 'PARADEEP', 'PATANJALI', 'PERSISTENT', 'PETRONET', 'PHOENIXLTD', 'PWL', 'PIDILITIND', 'PINELABS', 'PIRAMALFIN', 'PPLPHARMA', 'POLYMED', 'POLYCAB', 'POONAWALLA', 'PFC', 'POWERGRID', 'PREMIERENE', 'PRESTIGE', 'PFOCUS', 'PRIVISCL', 'PNB', 'RRKABEL', 'RBLBANK', 'RECLTD', 'RHIM', 'RITES', 'RADICO', 'RVNL', 'RAILTEL', 'RAINBOW', 'RKFORGE', 'REDINGTON', 'RELIANCE', 'RPOWER', 'RUBICON', 'SBICARD', 'SBILIFE', 'SJVN', 'SHRIPISTON', 'SRF', 'SAGILITY', 'SAILIFE', 'SAMMAANCAP', 'MOTHERSON', 'SANSERA', 'SARDAEN', 'SCHAEFFLER', 'SCHNEIDER', 'SCI', 'SHREECEM', 'SHRIRAMFIN', 'SHYAMMETL', 'ENRIN', 'SIEMENS', 'SIGNATURE', 'SOBHA', 'SOLARINDS', 'SONACOMS', 'STARHEALTH', 'SBIN', 'SAIL', 'STLTECH', 'SUMICHEM', 'SUNPHARMA', 'SUNTV', 'SUNDARMFIN', 'SUPREMEIND', 'SUZLON', 'SWANCORP', 'SWIGGY', 'SYNGENE', 'SYRMA', 'TBOTEK', 'TDPOWERSYS', 'TVSMOTOR', 'TATACAP', 'TATACHEM', 'TATACOMM', 'TCS', 'TATACONSUM', 'TATAELXSI', 'TATAINVEST', 'TMCV', 'TMPV', 'TATAPOWER', 'TATASTEEL', 'TATATECH', 'TTML', 'TECHM', 'TECHNOE', 'TEGA', 'TEJASNET', 'TENNIND', 'THANGAMAYL', 'NIACL', 'RAMCOCEM', 'THERMAX', 'TIMKEN', 'TITAGARH', 'TITAN', 'TORNTPHARM', 'TORNTPOWER', 'TARIL', 'TRENT', 'TRIDENT', 'TRITURBINE', 'TIINDIA', 'UCOBANK', 'UNOMINDA', 'UPL', 'UTIAMC', 'ULTRACEMCO', 'UNIONBANK', 'UBL', 'UNITDSPR', 'URBANCO', 'USHAMART', 'VTL', 'VBL', 'VAML', 'VISL', 'VEDL', 'VOGL', 'VEDPOWER', 'VIJAYA', 'VMM', 'IDEA', 'VOLTAS', 'WAAREEENER', 'WELCORP', 'WELSPUNLIV', 'WHIRLPOOL', 'WIPRO', 'WOCKPHARMA', 'YESBANK', 'ZFCVINDIA', 'ZEEL', 'ZENTEC', 'ZENSARTECH', 'ZYDUSLIFE', 'ZYDUSWELL', 'ECLERX']}
BUILTIN = dict(BUNDLED)


class Upstream(Exception):
    def __init__(self, status, message):
        self.status = status
        super().__init__(message)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Pace:
    def __init__(self):
        self.lock = threading.Lock()
        self.next_call = 0

    def wait(self):
        with self.lock:
            current = time.monotonic()
            turn = max(current, self.next_call)
            self.next_call = turn + 0.26
        time.sleep(max(0, turn - time.monotonic()))


DATA_PACE = Pace()
QUOTE_PACE = Pace()


def request(token, path, params, as_csv=False, data_api=False):
    (DATA_PACE if data_api else QUOTE_PACE).wait()
    url = CASH + path + "?" + urlencode(params)
    req = Request(url, headers={"Authorization": token, "Accept": "text/csv" if as_csv else "application/json"})
    try:
        with build_opener(NoRedirect()).open(req, timeout=7) as response:
            raw = response.read(20_000_001)
        if len(raw) > 20_000_000:
            raise ValueError("Oversized response")
        return raw.decode("utf-8-sig") if as_csv else json.loads(raw)
    except HTTPError as error:
        messages = {401: "INDstocks rejected the token. Generate or paste a valid access token.",
                    403: "INDstocks denied access. Check token permissions and your INDstocks account.",
                    429: "INDstocks rate limit reached. The app will retry."}
        raise Upstream(error.code, messages.get(error.code, f"INDstocks responded with HTTP {error.code}.")) from error
    except (OSError, ValueError) as error:
        raise Upstream(502, "Could not reach INDstocks or its response was invalid.") from error


def float_field(value):
    try:
        number = float(value)
        return number if math.isfinite(number) else None
    except (TypeError, ValueError, OverflowError):
        return None


def candles_for(data, code):
    item = data.get(code)
    rows = item.get("candles") if isinstance(item,dict) else None
    return rows if isinstance(rows,list) else []


def opening_candle(entries, start):
    for bar in entries:
        if not isinstance(bar, dict) or float_field(bar.get("ts")) != start:
            continue
        o, h, l, c, v = (float_field(bar.get(field)) for field in "ohlcv")
        if None not in (o,h,l,c,v) and 0 < l <= min(o,c) <= max(o,c) <= h and v >= 0 and v.is_integer():
            return {"o":o,"h":h,"l":l,"c":c,"v":int(v)}
    return None


def confirmed_candles(orb, entries, start, end):
    """Decode only closed, session-aligned three-minute bars."""
    for entry in entries:
        if not isinstance(entry,dict):
            continue
        stamp = float_field(entry.get("ts"))
        close,high,low = (float_field(entry.get(key)) for key in ("c","h","l"))
        if (stamp is None or stamp < start or stamp+CANDLE_SECONDS > end
                or stamp >= start+WINDOW_SECONDS or (stamp-start)%CANDLE_SECONDS
                or None in (close,high,low) or not 0 < low <= close <= high):
            continue
        direction = "long" if close > orb["h"] else "short" if close < orb["l"] else None
        yield {"at":int(stamp+CANDLE_SECONDS),"close":close,"side":direction,
               "window":int((stamp-start)//CANDLE_SECONDS)+1}


def instruments_from_csv(raw):
    lookup = {}
    for row in csv.DictReader(io.StringIO(raw)):
        if row.get("EXCH", "").strip().upper() != "NSE" or row.get("SERIES", "").strip().upper() != "EQ":
            continue
        symbol = row.get("TRADING_SYMBOL", "").strip().upper()
        code = row.get("SECURITY_ID", "").strip()
        if SYMBOL.fullmatch(symbol) and code.isdigit():
            lookup.setdefault(symbol, code)
    return lookup


def nifty_index_code(raw):
    for row in csv.reader(io.StringIO(raw)):
        if len(row) < 3 or row[0].strip().upper() != "NSE":
            continue
        number = row[2].strip()
        name = re.sub(r"[^A-Z0-9]", "", row[1].upper())
        if name == "NIFTY50" and number.isdigit():
            return "NIDX_"+number
    raise Upstream(502,"Nifty 50 could not be mapped in the INDstocks index master.")


def nifty_candle(payload, code, start, end):
    best = None
    for entry in candles_for(payload,code):
        if not isinstance(entry,dict):
            continue
        stamp = float_field(entry.get("ts"))
        op,high,low,close = (float_field(entry.get(k)) for k in "ohlc")
        if (stamp is None or stamp%60 or not start <= stamp < end or
                None in (op,high,low,close) or not 0 < low <= min(op,close) <= max(op,close) <= high):
            continue
        if best is None or stamp > best["open_at"]:
            best={"open_at":int(stamp),"close_at":int(stamp)+60,"o":op,"h":high,"l":low,"c":close}
    return best


class NiftyChecker:
    def __init__(self):
        self.lock = threading.Lock()
        self.index_code = None
        self.cached = None
        self.checked = 0

    def check(self, token):
        if not token:
            raise Upstream(409,"Connect INDstocks before checking the Nifty candle.")
        with self.lock:
            now = datetime.now(IST)
            if self.cached is not None and time.monotonic()-self.checked < 6:
                return self.cached
            opened = int(now.replace(hour=9,minute=15,second=0,microsecond=0).timestamp())
            closed = int(now.replace(hour=15,minute=30,second=0,microsecond=0).timestamp())
            now_s = now.timestamp()
            end = min(closed,int(now_s//60)*60)
            result = {"source":"INDstocks · NSE Nifty 50","checked_at":now_s,"candle":None,
                      "status":"Waiting for first completed candle","delay_minutes":None,"expected_close":None}
            if now.weekday() >= 5:
                result["status"] = "Outside the regular session"
            elif end <= opened:
                result["status"] = ("Market opens at 09:15 IST" if now_s < opened
                                    else "Waiting for the 09:15–09:16 candle to close")
            else:
                if self.index_code is None:
                    raw = request(token,"/market/instruments",{"source":"index"},as_csv=True,data_api=True)
                    self.index_code = nifty_index_code(raw)
                start = max(opened,end-900)
                params={"scrip-codes":self.index_code,"start_time":start*1000,"end_time":end*1000}
                payload=request(token,"/market/historical/1minute",params,data_api=True)
                if not isinstance(payload,dict) or payload.get("success") is not True or not isinstance(payload.get("data"),dict):
                    raise Upstream(502,"INDstocks did not return a valid one-minute Nifty 50 response.")
                candle=nifty_candle(payload["data"],self.index_code,start,end)
                result["candle"]=candle
                # Give the newest closed minute 10 seconds to publish before marking it delayed.
                expected=max(opened+60,min(closed,int((now_s-10)//60)*60))
                result["expected_close"]=expected
                if not candle:
                    result["status"]="No recent Nifty 50 candle returned"
                elif now_s >= closed:
                    result["status"]="Market closed · last available candle"
                else:
                    delay=max(0,(expected-candle["close_at"])//60)
                    result["delay_minutes"]=delay
                    result["status"]="Current" if not delay else "Delayed"
            self.cached,self.checked=result,time.monotonic()
            return result


class Feed:
    def __init__(self, token, symbols):
        self.token, self.symbols = token, symbols
        self.lock = threading.RLock()
        self.stop = threading.Event()
        self.rows = {s:{"s":s,"sector":BUILTIN.get(s,"")} for s in symbols}
        self.state = "Connecting"
        self.stream = "Waiting"
        self.note = ""
        self.stream_note = ""
        self.last_tick = None
        self.last_quote = None
        self.sample = None
        self.date = None
        self.socket = None
        self.wanted = {}
        self.reverse = {}
        self.window_start = None
        self.window_retries = {}
        self.window_state = "Waiting for breakout window"
        self.next_retry = {}
        self.range_state = "Waiting for instrument mapping"
        self.scan_requested = threading.Event()
        self.nifty_checker = NiftyChecker()
        self.test_now = threading.Event()
        self.running = threading.Thread(target=self.run, daemon=True)

    def close(self):
        self.stop.set()
        if self.socket is not None:
            threading.Thread(target=self.socket.close, daemon=True).start()
        self.token = ""

    def quote(self):
        names = list(self.wanted)
        quotes = {}
        for offset in range(0,len(names),250):
            if self.stop.is_set():
                return
            part = names[offset:offset+250]
            params = {"scrip-codes": ",".join("NSE_"+self.wanted[s] for s in part)}
            result = request(self.token, "/market/quotes/full", params)
            if not isinstance(result,dict) or result.get("status") != "success" or not isinstance(result.get("data"), dict):
                raise Upstream(502, "INDstocks did not return usable quote data.")
            quotes.update(result["data"])
        received, usable = time.time(), []
        with self.lock:
            if self.stop.is_set():
                return
            for name in names:
                q = quotes.get("NSE_"+self.wanted[name]) or {}
                ltp = float_field(q.get("live_price"))
                if ltp is None or ltp <= 0:
                    continue
                prev, op = float_field(q.get("prev_close")), float_field(q.get("day_open"))
                row = self.rows[name]
                row.update(rest=ltp, rest_at=received, prev=prev, day_pct=float_field(q.get("day_change_percentage")),
                           day_vol=float_field(q.get("volume")), gap=(op/prev-1)*100 if prev and op else None)
                usable.append(name)
            if not usable:
                raise Upstream(502, "INDstocks returned no prices for your watchlist.")
            self.last_quote = received
            self.sample = "SBIN" if "SBIN" in usable else usable[0]
            self.state, self.note = "API verified", ""

    def history_group(self, group, start):
        if self.stop.is_set():
            return
        params = {"scrip-codes": ",".join("NSE_"+self.wanted[s] for s in group),
                  "start_time":start*1000,"end_time":(start+900)*1000}
        result = request(self.token, "/market/historical/15minute", params, data_api=True)
        if not isinstance(result,dict) or result.get("success") is not True or not isinstance(result.get("data"), dict):
            raise Upstream(502, "INDstocks did not return a successful opening candle response.")
        with self.lock:
            if self.stop.is_set():
                return
            for name in group:
                entries = candles_for(result["data"],"NSE_"+self.wanted[name])
                candle = opening_candle(entries,start)
                if candle:
                    self.rows[name]["orb"] = candle

    def fetch_ranges(self, now):
        if now.weekday() >= 5:
            self.range_state = "Weekend · next regular session"
            return
        start = int(now.replace(hour=9, minute=15, second=0, microsecond=0).timestamp())
        if now.timestamp() < start+903:
            self.range_state = "Opening range available after 09:30 IST"
            return
        current = time.monotonic()
        pending = [s for s in self.wanted if not self.rows[s].get("orb") and current >= self.next_retry.get(s, 0)]
        if not pending:
            return
        self.range_state = "Loading 09:15–09:30 candles"
        for i in range(0, len(pending), 5):
            for s in pending[i:i+5]:
                self.next_retry[s] = current + 75
        with ThreadPoolExecutor(max_workers=5) as pool:
            for item in pool.map(lambda g: self.try_history(g, start), [pending[i:i+5] for i in range(0,len(pending),5)]):
                if item and not self.stop.is_set():
                    self.note = item
        if self.stop.is_set():
            return
        count = sum("orb" in self.rows[s] for s in self.wanted)
        self.range_state = ("Opening range complete" if count == len(self.wanted)
                            else f"{count}/{len(self.wanted)} ranges ready · retrying gaps")

    def try_history(self, group, start):
        try:
            self.history_group(group, start)
        except Upstream as error:
            return str(error)
        return None

    def review_group(self, group, start, end):
        if self.stop.is_set():
            return None
        params = {"scrip-codes": ",".join("NSE_"+self.wanted[s] for s in group),
                  "start_time":start*1000,"end_time":end*1000}
        try:
            result = request(self.token, "/market/historical/3minute", params, data_api=True)
            if not isinstance(result,dict) or result.get("success") is not True or not isinstance(result.get("data"),dict):
                raise Upstream(502,"INDstocks did not return usable breakout-window candles.")
        except Upstream as error:
            return str(error)
        with self.lock:
            if self.stop.is_set():
                return None
            for name in group:
                row = self.rows[name]
                entries = candles_for(result["data"],"NSE_"+self.wanted[name])
                by_window = {bar["window"]:bar for bar in row.get("closed_candles",[])}
                for bar in confirmed_candles(row["orb"],entries,start,end):
                    by_window[bar["window"]] = bar
                row["closed_candles"] = sorted(by_window.values(),key=lambda bar:bar["window"])
                row["reviewed"] = len(by_window)
        return None

    def review_windows(self, now):
        start = self.window_start
        if now.weekday() >= 5:
            self.window_state = "Waiting for the next regular session"
            return
        # Give the provider a few seconds to publish the final candle.
        expected = min(3,max(0,int((now.timestamp()-start-4)//CANDLE_SECONDS)))
        if expected == 0:
            self.window_state = "First confirmation candle closes at 09:33 IST"
            return
        end = start+expected*CANDLE_SECONDS
        self.window_state = (f"Reviewing {expected}/3 completed breakout candles" if expected < 3
                             else "Breakout window closed · reviewing all three candles")
        current = time.monotonic()
        pending = [s for s in self.wanted if self.rows[s].get("orb") and
                   self.rows[s].get("reviewed",0) < expected and
                   current >= self.window_retries.get((s,end),0)]
        if pending:
            for s in pending:
                self.window_retries[(s,end)] = current+60
            groups = [pending[i:i+5] for i in range(0,len(pending),5)]
            with ThreadPoolExecutor(max_workers=5) as pool:
                for error in pool.map(lambda g:self.review_group(g,start,end),groups):
                    if error and not self.stop.is_set():
                        self.note = error
        if expected == 3 and all(self.rows[s].get("reviewed",0) == 3 for s in self.wanted):
            self.window_state = "Window closed · all mapped symbols reviewed"

    def set_session(self, now):
        with self.lock:
            self.date = now.date()
            self.window_start = int(now.replace(hour=9,minute=30,second=0,microsecond=0).timestamp())
            for row in self.rows.values():
                for key in set(row)-{"s","sector","mapped"}:
                    del row[key]
            self.last_tick = self.last_quote = None
            self.next_retry.clear()
            self.window_retries.clear()

    def receive(self, message):
        try:
            tick = json.loads(message)
            if isinstance(tick, str):
                tick = json.loads(tick)
            code = str(tick.get("instrument","")).removeprefix("NSE:")
            name = self.reverse.get(code)
            price = float_field(tick.get("data",{}).get("ltp"))
            stamp = float_field(tick.get("timestamp"))
            if not name or price is None or price <= 0 or stamp is None or stamp < 1e12:
                return
            stamp /= 1000
            received = time.time()
            if stamp > received+10 or datetime.fromtimestamp(stamp,IST).date() != self.date:
                return
            with self.lock:
                row = self.rows[name]
                if not self.stop.is_set() and stamp >= row.get("tick",0):
                    row.update(ltp=price,tick=stamp,tick_received=received)
                    self.last_tick = max(self.last_tick or 0,stamp)
                    self.stream = "Streaming"
        except (ValueError, TypeError, AttributeError, OverflowError, OSError):
            return

    def stream_run(self):
        try:
            import websocket
        except ImportError:
            self.stream = "Dependency missing · REST snapshot only"
            self.stream_note = "Install websocket-client for timestamped streaming."
            return
        delay = 2
        while not self.stop.is_set():
            if datetime.now(IST).weekday() >= 5:
                self.stream = "Weekend · waiting"
                self.stop.wait(60)
                continue

            def opened(ws):
                self.stream = "Connected · waiting for ticks"
                self.stream_note = ""
                all_codes = ["NSE:"+x for x in self.wanted.values()]
                for i in range(0,len(all_codes),100):
                    ws.send(json.dumps({"action":"subscribe","mode":"ltp","instruments":all_codes[i:i+100]}))

            def failed(_ws, error):
                status = getattr(error, "status_code", None)
                self.stream_note = f"INDstocks WebSocket HTTP {status}." if status else "INDstocks WebSocket connection interrupted."

            self.stream = "Connecting"
            self.socket = websocket.WebSocketApp(STREAM, header={"Authorization":self.token},
                                                 on_open=opened,on_message=lambda _,msg:self.receive(msg),
                                                 on_error=failed)
            try:
                self.socket.run_forever(origin=None, suppress_origin=True)
            except (OSError, websocket.WebSocketException):
                self.stream_note = "Could not open the INDstocks WebSocket."
            if self.stream == "Streaming":
                delay = 2
            self.stream = "Disconnected · retrying"
            self.stop.wait(delay)
            delay = min(30,delay*2)

    def run(self):
        try:
            raw = request(self.token, "/market/instruments", {"source":"equity"}, as_csv=True, data_api=True)
            lookup = instruments_from_csv(raw)
            if not lookup:
                raise Upstream(502,"The INDstocks equity master contained no usable NSE EQ instruments.")
            with self.lock:
                self.wanted = {s:lookup[s] for s in self.symbols if s in lookup}
                self.reverse = {v:k for k,v in self.wanted.items()}
                for name in self.symbols:
                    self.rows[name]["mapped"] = name in self.wanted
            if not self.wanted:
                raise Upstream(400,"None of the watchlist symbols matched the INDstocks NSE equity master.")
            self.set_session(datetime.now(IST))
            self.quote()
        except Upstream as error:
            self.state,self.note = "Connection failed",str(error)
            return

        self.range_state = "Click Run Scan to load the opening range"
        self.window_state = "Ready for manual scan"
        stream_started = False

        def refresh_quotes():
            while not self.stop.is_set():
                manual = self.test_now.wait(15)
                self.test_now.clear()
                if self.stop.is_set():
                    return
                if not manual and not self.scan_requested.is_set():
                    continue
                try:
                    self.quote()
                except Upstream as error:
                    self.state,self.note = ("Token rejected" if error.status in (401,403) else "Quote check failed"),str(error)
        threading.Thread(target=refresh_quotes,daemon=True).start()
        while not self.stop.is_set():
            now = datetime.now(IST)
            if self.date != now.date():
                self.scan_requested.clear()
                self.set_session(now)
                self.range_state = "New session · click Run Scan"
                self.window_state = "Ready for manual scan"
            if not self.scan_requested.wait(0.5):
                continue
            if self.stop.is_set():
                return
            if not stream_started:
                threading.Thread(target=self.stream_run,daemon=True).start()
                stream_started = True
            self.fetch_ranges(now)
            self.review_windows(datetime.now(IST))
            self.stop.wait(2)

    def snapshot(self):
        with self.lock:
            return {"state":self.state,"stream":self.stream,"note":self.note,"stream_note":self.stream_note,
                    "last_tick":self.last_tick,"last_quote":self.last_quote,"sample":self.sample,
                    "range_state":self.range_state,"window_state":self.window_state,"window_start":self.window_start,
                    "mode":"INDstocks","now":time.time(),"scan_active":self.scan_requested.is_set(),
                    "rows":[dict(row) for row in self.rows.values()]}


def demo():
    now = time.time()
    figures = [
        ("RELIANCE",1420,1434,1413,1431,3150000,1438.55,2),
        ("SBIN",887,895,883,893,2718000,897.20,1),
        ("TCS",3062,3088,3059,3070,624100,3077.0,4),
        ("INFY",1520,1524,1509,1511,1684000,1506.4,3),
        ("HDFCBANK",998,1005,994,1002,2993000,1001.3,18),
        ("TATAPOWER",418,424,417,423,771200,423.3,7),
        ("BHARTIARTL",1900,1916,1895,1910,961000,1911.8,4),
        ("AXISBANK",1251,1260,1248,1255,1042800,1251.5,6)
    ]
    rows=[]
    for s,o,h,l,c,v,ltp,age in figures:
        rows.append({"s":s,"sector":BUILTIN.get(s,""),"mapped":True,"orb":{"o":o,"h":h,"l":l,"c":c,"v":v},
                     "ltp":ltp,"tick":now-age,"tick_received":now-age+0.08,
                     "day_vol":int(v*2.7),"gap":(o/c-1)*100,"day_pct":(ltp/o-1)*100})
    start = int(datetime.now(IST).replace(hour=9,minute=30,second=0,microsecond=0).timestamp())
    fixtures = {
        "RELIANCE":{1:(1437,"long")},
        "SBIN":{2:(897.20,"long")},
        "INFY":{2:(1506.40,"short")},
        "AXISBANK":{3:(1246,"short")},
    }
    for row in rows:
        closing = fixtures.get(row["s"],{})
        candles=[]
        for window in range(1,4):
            close,side = closing.get(window,(row["orb"]["c"],None))
            candles.append({"at":start+window*CANDLE_SECONDS,"close":close,"side":side,"window":window})
        row.update(closed_candles=candles,reviewed=3)
    return {"mode":"Demo","state":"Illustrative data","stream":"Simulated","range_state":"Example opening ranges",
            "window_state":"Simulated breakout window","window_start":start,
            "now":now,"last_tick":None,"last_quote":None,"sample":"SBIN","rows":rows}

WINDOWS = {1: "09:30–09:33", 2: "09:33–09:36", 3: "09:36–09:39"}
UNIVERSES = {"Nifty 50": "50", "Nifty 100": "100", "Nifty 500": "500", "Custom": None}


class SessionFeed(Feed):
    """Stop the broker connection if the browser stops refreshing this session."""

    def __init__(self, token, symbols):
        super().__init__(token, symbols)
        self.last_seen = time.monotonic()

    def start(self):
        self.running.start()
        threading.Thread(target=self.expire_if_idle, daemon=True).start()

    def expire_if_idle(self):
        while not self.stop.wait(10):
            if time.monotonic() - self.last_seen > 120:
                self.close()

    def snapshot(self):
        self.last_seen = time.monotonic()
        if self.stop.is_set():
            return {"mode": "Idle", "state": "Session expired", "rows": []}
        return super().snapshot()


def replace_feed(token, symbols):
    current = st.session_state.pop("feed", None)
    st.session_state.pop("nifty_result", None)
    if current:
        current.close()
    if token:
        st.session_state.feed = SessionFeed(token, symbols)
        st.session_state.feed.start()


def fmt_time(stamp):
    if stamp is None:
        return "—"
    return datetime.fromtimestamp(stamp, IST).strftime("%H:%M:%S IST")


def fmt_price(value):
    return "—" if value is None else f"₹{value:,.2f}"


def is_fresh(row, snap):
    if not row.get("tick") or snap.get("stream") != "Streaming":
        return False
    now = datetime.fromtimestamp(snap["now"], IST)
    return (
        now.weekday() < 5 and clock(9, 15) <= now.time() < clock(15, 30)
        and 0 <= snap["now"] - row["tick"] <= 15
    )


def price_info(row, snap):
    if snap["mode"] == "Demo":
        return row.get("ltp"), "Sample", row.get("tick")
    if is_fresh(row, snap):
        return row.get("ltp"), "Live stream", row.get("tick")
    if row.get("rest") is not None and (
        row.get("ltp") is None or snap["now"] - row.get("rest_at", 0) <= 40
    ):
        return row["rest"], "REST fetch time", row.get("rest_at")
    if row.get("ltp") is not None:
        return row["ltp"], "Last stream", row.get("tick")
    return None, "—", None


def matches(row, direction, candle_choice):
    confirmations = [bar for bar in row.get("closed_candles", []) if bar["side"]]
    visible = [
        bar for bar in confirmations
        if (direction not in ("Long only", "Short only") or bar["side"] == direction.split()[0].lower())
        and (not candle_choice or bar["window"] == candle_choice)
    ]
    if direction == "All stocks" and not candle_choice:
        return confirmations, True
    if direction == "No breakout":
        return [], not candle_choice and row.get("reviewed") == 3 and not confirmations
    return visible, bool(visible)


def make_rows(snap, direction, candle, sort, term):
    rows = []
    for row in snap["rows"]:
        if term and term not in (row["s"] + " " + row["sector"]).casefold():
            continue
        bars, include = matches(row, direction, candle)
        if not include:
            continue
        orb = row.get("orb") or {}
        price, source, stamp = price_info(row, snap)
        if bars:
            confirming = " / ".join(
                f'{bar["side"].upper()} #{bar["window"]} · {WINDOWS[bar["window"]]} · {fmt_price(bar["close"])}'
                for bar in bars
            )
        elif row.get("mapped") is False:
            confirming = "Unmapped"
        elif row.get("reviewed") == 3:
            confirming = "No breakout"
        else:
            confirming = f'{row.get("reviewed", 0)}/3 candles checked'
        turn = orb["v"] * sum(orb[k] for k in "ohlc") / 4 / 1e7 if orb else None
        data = {
            "Stock": row["s"], "LTP": price, "Price source": source,
            "Timestamp": fmt_time(stamp), "Confirming candle": confirming,
            "OR open": orb.get("o"), "OR high": orb.get("h"), "OR low": orb.get("l"),
            "OR close": orb.get("c"), "OR volume": orb.get("v"), "OR turnover (₹ cr est.)": turn,
            "OR width (%)": (orb["h"] - orb["l"]) / orb["o"] * 100 if orb else None,
            "Day volume": row.get("day_vol"), "Day change (%)": row.get("day_pct"),
        }
        rows.append(data)
    keys = {"Opening volume": "OR volume", "Opening turnover": "OR turnover (₹ cr est.)", "Range width": "OR width (%)"}
    if sort == "Symbol":
        return sorted(rows, key=lambda row: row["Stock"])
    key = keys[sort]
    return sorted(rows, key=lambda row: (row[key] is None, -(row[key] or 0), row["Stock"]))


st.set_page_config(page_title="ULTIMATE DAY TRADING", page_icon="📈", layout="wide")
st.title("ULTIMATE DAY TRADING")
st.caption("NSE cash equity · Opening range 09:15–09:30 IST · Confirmation closes at 09:33, 09:36 and 09:39")
scanner_tab, api_tab, checker_tab = st.tabs(["Scanner", "API & Connections", "Live Checker"])

with scanner_tab:
    label = st.selectbox("Universe", list(UNIVERSES), index=2)
    if label == "Custom":
        raw = st.text_area("NSE symbols", "SBIN, RELIANCE, INFY", help="Separate with commas, spaces or newlines.")
        parsed = [s.removeprefix("NSE:").removesuffix(".NS") for s in re.split(r"[\s,;]+", raw.upper().strip()) if s]
        symbols = tuple(dict.fromkeys(parsed))
        valid = bool(symbols and len(symbols) <= MAX_WATCH and all(SYMBOL.fullmatch(s) for s in symbols))
        if not valid:
            st.error(f"Enter between 1 and {MAX_WATCH} valid NSE symbols.")
    else:
        symbols = tuple(PRESETS[UNIVERSES[label]])
        valid = True
        st.caption(f"{len(symbols)} securities in the bundled NSE constituent snapshot.")

with api_tab:
    st.subheader("INDstocks access token")
    st.markdown("[Generate your access token in INDstocks](https://www.indstocks.com/app/api-trading/access-tokens).")
    with st.form("connect", clear_on_submit=True):
        token = st.text_input("Access token", type="password", max_chars=4096)
        submitted = st.form_submit_button("Connect & test", disabled=not valid)
    if submitted:
        value = token.strip()
        if not re.fullmatch(r"[!-~]{8,4096}", value):
            st.error("Paste your INDstocks access token.")
        else:
            st.session_state.show_demo = False
            replace_feed(value, symbols)
    if st.button("Disconnect"):
        replace_feed(None, ())
        st.session_state.show_demo = False
    st.caption("Your token is kept in memory for this browser session. Paste it again after a browser reload or idle timeout.")

current = st.session_state.get("feed")
if current and valid and tuple(current.symbols) != symbols:
    replace_feed(current.token, symbols)


@st.fragment(run_every="2s")
def scanner():
    current = st.session_state.get("feed")
    if current and current.stop.is_set():
        st.session_state.pop("feed")
        current = None
    if not valid:
        st.info("Use a valid watchlist to enable the scan.")
        return
    snap = current.snapshot() if current else (
        demo() if st.session_state.get("show_demo") else {"mode": "Idle", "state": "Disconnected", "rows": []}
    )
    controls = st.columns(2)
    ready = snap["state"] == "API verified" and not snap.get("scan_active")
    if controls[0].button("Run Scan", type="primary", disabled=not ready):
        current.range_state = "Scan started · preparing the opening range"
        current.scan_requested.set()
        snap = current.snapshot()
    if controls[1].button("Load sample data", disabled=current is not None):
        st.session_state.show_demo = True
        snap = demo()

    if snap["mode"] == "Idle":
        st.info("Paste your token in API & Connections, then open Scanner and tap Run Scan.")
        return
    if snap["mode"] == "Demo":
        st.warning("Sample data")
    else:
        st.caption(f'API: {snap["state"]} · Price stream: {snap.get("stream", "Waiting")}')
        if snap.get("note"):
            st.warning(snap["note"])
        if snap.get("stream_note"):
            st.caption(snap["stream_note"])
        sample = next((r for r in snap["rows"] if r["s"] == snap.get("sample")), None)
        if sample:
            price, source, stamp = price_info(sample, snap)
            st.caption(f'Sample {sample["s"]} · {fmt_price(price)} · {source} · {fmt_time(stamp)}')
        if not snap.get("scan_active"):
            st.info("Tap Run Scan once the connection is verified.")
            return
        st.caption(" · ".join(x for x in [snap.get("range_state"), snap.get("window_state")] if x))

    rows = snap["rows"]
    long_count = sum(any(c["side"] == "long" for c in r.get("closed_candles", [])) for r in rows)
    short_count = sum(any(c["side"] == "short" for c in r.get("closed_candles", [])) for r in rows)
    metrics = st.columns(3)
    metrics[0].metric("Opening ranges", f'{sum(bool(r.get("orb")) for r in rows)} / {len(rows)}')
    metrics[1].metric("Long confirmations", long_count)
    metrics[2].metric("Short confirmations", short_count)
    f1, f2 = st.columns(2)
    direction = f1.selectbox("Signals", ["Breakouts only", "Long only", "Short only", "All stocks", "No breakout"])
    candle = f2.selectbox("Candle", [0, 1, 2, 3], format_func=lambda n: "Any candle" if n == 0 else f"#{n} · {WINDOWS[n]}")
    f3, f4 = st.columns(2)
    sort = f3.selectbox("Sort by", ["Opening volume", "Opening turnover", "Range width", "Symbol"])
    term = f4.text_input("Find a stock or sector").strip().casefold()
    visible = make_rows(snap, direction, candle, sort, term)
    if visible:
        st.dataframe(visible, hide_index=True, width="stretch")
    else:
        st.info("No rows match these filters. Select All stocks to inspect candle coverage.")
    st.caption("Long requires a completed candle close strictly above the opening high. Short requires a close strictly below the opening low.")


with scanner_tab:
    scanner()

@st.fragment(run_every="12s")
def live_checker():
    st.subheader("Nifty 50 · Latest completed 1-minute candle")
    current = st.session_state.get("feed")
    ready = bool(current and current.token and not current.stop.is_set() and current.state == "API verified")
    clicked = st.button("Check latest candle", type="primary", disabled=not ready)
    automatic = st.checkbox("Refresh every 12 seconds", disabled=not ready)
    if not ready:
        st.info("Connect INDstocks in API & Connections first. Run Scan is optional for this check.")
        return
    if clicked or automatic:
        try:
            st.session_state.nifty_result = current.nifty_checker.check(current.token)
        except Upstream as error:
            st.session_state.pop("nifty_result",None)
            st.error(str(error))
            return
    result = st.session_state.get("nifty_result")
    if not result:
        return
    candle = result["candle"]
    if result["status"] == "Current":
        st.success("Current · INDstocks")
    elif result["status"] == "Delayed":
        st.warning(f'Delayed by {result["delay_minutes"]} minute(s) · INDstocks')
    else:
        st.info(result["status"])
    if candle:
        st.write(f'{fmt_time(candle["open_at"])} → {fmt_time(candle["close_at"])}')
        cols = st.columns(4)
        for column, label, field in zip(cols, ("Open","High","Low","Close"), "ohlc"):
            column.metric(label, fmt_price(candle[field]))
    st.caption(f'Checked {fmt_time(result["checked_at"])} · Expected close {fmt_time(result["expected_close"])}')


with checker_tab:
    live_checker()
