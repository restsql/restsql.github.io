# Overview
This repo was hand crafted to run on Github Pages from content in the restsql-sdk/website. It originally ran on a GCP-hosted compute node. 

# Build procedure
1. Created restsql.github.io repo
2. Copied restsql-sdk/WebContent into it restsql.github.io repo root
3. Removed menu items:

    a. About > Explore Service
    b. API > Java API Javadoc
    c. API > HTTP API Explorer 
    d. API > HTTP API Swagger UI
    
4. Set up the Download html and dist files for latest, i.e. 0.8.13
5. Modify Java API Pages menu to point to ../examples.
6. Create index.html from examples content using new tools/generate-index.py
7. Expand javadoc jar into javadoc
8. Fix hyperlink ../README-FRAMEWORK-DEVELOPERS.md
9. Push as branch gh-pages
10. In restsql.github.io > Settings, configure Pages feature