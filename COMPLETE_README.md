# 🏏 Cricket Player Stats Search Web App (MVP)

A minimal full-stack web application that allows users to search for
cricket players by name and view their aggregated batting statistics
(ODI, T20I, Test).\
Built using Django REST Framework and ESPN Cricinfo data sources.

------------------------------------------------------------------------

## 🚀 Features

-   🔍 Search players by name\
-   📊 Aggregated stats (ODI, T20I, Test)\
-   🌐 REST API using Django\
-   ⚡ Lightweight MVP (no database required)\
-   🛠 Robust handling of scraping failures

------------------------------------------------------------------------

## 🏗️ Tech Stack

  Layer         Technology
  ------------- -------------------------------
  Backend       Django, Django REST Framework
  Data Source   ESPN Cricinfo
  Library       python-espncricinfo
  Parsing       BeautifulSoup
  Automation    Playwright (WebKit)
  Frontend      HTML, CSS, JavaScript
  CORS          django-cors-headers
  Language      Python

------------------------------------------------------------------------

## 📁 Folder Structure

    cricket_stats/
    │
    ├── cricket_project/
    │   ├── settings.py
    │   ├── urls.py
    │   └── wsgi.py
    │
    ├── cricket_api/
    │   ├── player_data.py
    │   ├── views.py
    │   └── urls.py
    │
    ├── frontend/
    │   └── index.html
    │
    ├── manage.py
    ├── requirements.txt
    └── README.md

------------------------------------------------------------------------

## ⚙️ Setup & Run

``` bash
cd cricket_stats
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
playwright install webkit
python manage.py runserver
```

------------------------------------------------------------------------

## 📡 API Endpoints

### GET /api/player/?name=`<player_name>`{=html}

Returns player stats.

### GET /api/players/

Returns available players list.

------------------------------------------------------------------------

## 🗺️ Name → ID Mapping

``` python
PLAYER_ID_MAP = {
    "virat kohli": "253802",
    "ms dhoni": "28081",
}
```

------------------------------------------------------------------------

# 🧠 Complete Approach (Start → End)

### 1. Problem Understanding

Goal was to build a system to search players by name and fetch stats.\
Challenge: Library requires player ID instead of name.

------------------------------------------------------------------------

### 2. Project Exploration

-   Identified Django structure\
-   Located API logic and settings\
-   Understood request flow

------------------------------------------------------------------------

### 3. Environment Setup

-   Created virtual environment\
-   Installed dependencies

#### Issue:

Invalid dependency version

#### Fix:

Updated python-espncricinfo version to 0.5.8

------------------------------------------------------------------------

### 4. Django Configuration Fix

#### Issue:

API endpoints failing

#### Cause:

Missing django.contrib.auth

#### Fix:

Added it to INSTALLED_APPS

------------------------------------------------------------------------

### 5. Core Feature Implementation

-   Implemented name → ID mapping\
-   Built API endpoint\
-   Connected frontend

------------------------------------------------------------------------

### 6. Major Runtime Issue

#### Error:

'NoneType' object has no attribute 'find_all'

------------------------------------------------------------------------

### 7. Root Cause Analysis

-   Library used HTML scraping\
-   ESPN changed page structure\
-   Parser failed

------------------------------------------------------------------------

### 8. Solution

Replaced scraping with: - ESPN Core API (JSON) - StatsGuru parsing

------------------------------------------------------------------------

### 9. Verification

-   Tested functions independently\
-   Verified API output\
-   Ran Django checks

------------------------------------------------------------------------

# 🐞 Debugging Approach

-   Inspected files (settings, views, player_data)\
-   Ran functions outside Django\
-   Checked HTTP responses manually\
-   Read library source code\
-   Replaced failing components

------------------------------------------------------------------------

# 🤖 Use of AI

AI was used for: - Understanding Django setup\
- Generating boilerplate code\
- Explaining errors

Manual debugging was used for: - Identifying scraping failure\
- Fixing core logic

------------------------------------------------------------------------

# 💡 Key Learnings

-   Verify dependencies\
-   Debug independently\
-   Avoid fragile scraping\
-   Use stable APIs

------------------------------------------------------------------------

## 👨‍💻 Author

Chandrasekhar Kundu\
https://github.com/Chandra01951
