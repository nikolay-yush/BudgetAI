# 📚 Documentation Guide

📝 This file defines rules how documentation is organized across *BudgetAI*.

## 🚨 Never do this in project:
- *Revealing inside code or docs sensetive data(secrets, tokens, real user data, prod hosts/IPs)*
- *Pulish sensetive date on public source like .env in github*

## Where docs live and how create new topic 

- `<docs>` - root folder for all project parts.
- <`tools`> - folder with main parts of projects (services,db`s, helpers, scripts...)
- `<app>` - part of project such as `backend`, `frontend`, `root`, `tg-bot`, `service`.
- `<module>`- subfolder for a specific <app><backend>(`users`, `auth`, `wallets`, `receipts`).
- `<assets>` -folder for stores text files, visual media(screenshots, UI captures, exported diagrams).

### Examples
  <docs>/<tools> ... - infrastructures services, libs, helpers 

  <docs>/<app>/<module>/ - <module.md> - module functionality overview
                         - <assets>
                         - <troubleshooting.md> -problem areas, bugs and fixes, 

- `docs/README.md` — documentation guide and conventions
- `docs/backend/auth/auth.md` — backend feature guide, descriptions, and architectural decision history
- `docs/frontend/troubleshooting.md` — frontend bugs and fixes history
- `docs/backend/assets/diagram.png` — backend explanatory diagrams


## Module.md
 
 A component of a program, such as a kernel, a feature, a file, etc.

📌 How fill module.md file

  # <Name>
    
  ## 🎯 Short overview 
    What is the module and what problem does it solve?

  ## ⚙️ Technical overview

  - **Data representation:**
    Description of data: model, structure, storage method, components...
    
  - **Processing flow:**
    Description of the processing: implementation, algorithms, stages, important notes, and potential problem areas

  - **Result:**
    A brief summary of the entire processing 

  ## 📝 Notes (`fill if needed`)

    Notes on terms, rules, and observations 

  ## 💡 Decisions

    Importance:
      🔴 - High - influence on architecture or behavior module
      🟠 - Medium - modification of partial functionality
      🔵 - Low - correction without radical changes

    📌 How fill
      [YYYY-MM-DD] <importance flag> short topic
        what's troubling here



## Troubleshooting.md `create file if needed`

  Log real issues, root causes, and fixes discovered during development.

  Priority flags:
    🟥 - Critical - Work is completely blocked. System outage, data breach, or revenue loss
    🟧 - High - сore functionality is broken with no available workaround
    🟨 - Medium - noticeable impact, but a workaround exists or only a subset of users is affected.
    🟦 - Low - non-critical inconveniences UI glitches, cosmetic tweaks

  📌 How fill troubleshooting.md

   # [YYYY-MM-DD] <priority flag> Short problem summary
   - **⚠️ Symptoms:**  
    Type of error or unexpected behavior occurred.
   
   - **🔎 Root Cause:** 
     Why it happened, the cause of the issue
      
   - **❤️‍🩹 Fix:** 
    How solved it.

## <Tools>
  Folders containing root scripts, databases, and auxiliary functions...

  📌 How fill tool file

  # <Name>

  ## 🎯 Short overview
    Purpose of the tool, and why it’s the best

  ## ⚙️ Technical overwiew
    Description of the tool, conventions, commands, and its purpose

   ## 📝 Notes (`fill if needed`)
    Notes on the features of the tools operation and settings
