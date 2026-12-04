# Work Log - Jaismine Kaur (300415820)

| Date | Hours | Description of work done |
|---|---|---|
| Sep 26, 2026 | 1.5 | Set up our shared project on GitHub: created the repository, invited Shashank as a collaborator, and made the first upload |
| Oct 9, 2026 | 1.0 | Read through the project to remind myself where we are, what the plan is, and what is due next |
| Oct 9, 2026 | 0.5 | Together with Shashank, created the project folders and the file that keeps large and private files out of GitHub |
| Oct 9, 2026 | 0.5 | Together with Shashank, downloaded the Vancouver crime data from the police open-data website and went through the quality report (928,362 rows, missing year 2022, 83K rows with no location) |
| Oct 9, 2026 | 0.25 | Helped write the document that explains our data - where it comes from, what each column means, and its known problems |
| Oct 9, 2026 | 0.25 | Read Shashank's first version of the security plan and gave feedback |
| Oct 9, 2026 | 0.25 | Together with Shashank, went through the data cleaning steps (removed repeated rows; 928,362 down to 893,851 rows) |
| Oct 9, 2026 | 0.25 | Read the privacy notes document and checked it over |
| Oct 9, 2026 | 0.25 | Updated the README progress table and uploaded the work to GitHub |
| Oct 11, 2026 | 1.0 | Set up the coding environment on my own computer and installed all the needed tools |
| Oct 11, 2026 | 1.0 | Ran the whole data preparation process myself from start to finish: download, quality check, and cleaning |
| Oct 11, 2026 | 0.5 | Read the three data preparation scripts and their reports so I understand how each step works |
| Oct 11, 2026 | 0.5 | Read the data explanation and privacy documents |
| Oct 11, 2026 | 0.5 | Opened the app and explored it: the overview page, the time-patterns page, and the add-incident page with its three user roles |
| Oct 11, 2026 | 0.5 | Read through the app's structure: how the pages connect, the login system, and how data is loaded |
| Oct 11, 2026 | 0.5 | Read the automated tests and ran them (14 passing) |
| Oct 11, 2026 | 0.5 | Made a small app change: removed the course-code label from the sidebar and uploaded it |
| Oct 11, 2026 | 1.5 | Explored the data for patterns: when crimes happen during the day (and found that violent crimes have their exact time hidden on purpose), and how COVID changed the numbers |
| Oct 11, 2026 | 1.0 | Wrote a notebook that documents 5 findings with charts |
| Oct 11, 2026 | 1.0 | Read about ways to explore data and thought about how to remove repeated rows |
| Oct 12, 2026 | 1.0 | Cleaned up the notebook: better headings and a clearer layout |
| Oct 12, 2026 | 0.5 | Prepared Progress Report #1: the hours table, the summary, the list of uploaded work, and the AI-use section |
| Oct 16, 2026 | 1.5 | Built the statistics page: two "is there a connection?" tests (crime type vs season, crime type vs day of week) with easy-to-read results and tables |
| Oct 16, 2026 | 3.0 | Chased and fixed a bug where dates were being saved in two different formats, which broke anything that used dates; fixed the saving side and made the reading side safe too |
| Oct 22, 2026 | 1.0 | Looked through the project to pick a feature I could build completely - from the screen to the database and back - for the mid-course demo; chose the Add Incident feature |
| Oct 22, 2026 | 1.5 | Built the Add Incident feature end to end: a form with checks, saved into a database with safe queries, each record stored with who added it and when, and shown in the app |
| Oct 22, 2026 | 1.0 | Wrote tests for the database, including trying fake "hacking" inputs to check they are stored as plain text and cannot break anything (51 tests passing) |
| Oct 22, 2026 | 1.5 | Combined my work with Shashank's overlapping changes (login lockout and the Audit Log page) and updated the Security page statuses |
| Oct 22, 2026 | 1.0 | Practiced the demo flow (login, roles, audit trail) and made a cheat sheet for the presentation |
| Oct 22, 2026 | 1.0 | Tested the Crime Map as if I were seeing it for the first time and listed what felt unclear (color meaning, hover info, circle sizes) |
| Oct 22, 2026 | 1.0 | Redesigned the map page for everyday users: a simple how-to guide, big-picture numbers, automatically written neighbourhood summaries, and a full details table |
| Oct 22, 2026 | 1.5 | Fixed the map interactivity: switched to a map tool whose hover popups and click-to-highlight work reliably |
| Oct 22, 2026 | 0.5 | Fixed the broken map background (the old free map provider started asking for an API key) by switching to a free street-map provider |
| Oct 22, 2026 | 1.0 | Fixed a crash that happened when a filter left no usable location data, and added a test so it cannot happen again (62 tests passing) |
| Oct 23, 2026 | 1.0 | Started planning the neighbourhood map feature: decided to show neighbourhood-level summaries instead of exact points to protect privacy, and sketched how the page should flow |
| Oct 23, 2026 | 1.5 | Worked on the location math: converted the data's map coordinates into latitude and longitude using standard formulas, and checked the results against known Vancouver places |
| Oct 23, 2026 | 1.0 | Planned the forecast feature: decided to predict monthly crime counts using the average of recent months, and to honestly show how wrong the guess has been |
| Oct 23, 2026 | 1.5 | Built the forecast feature: pick a crime type, see the next 12 months predicted, and see how accurate it was in the past compared with a "same as last year" guess |
| Oct 23, 2026 | 0.5 | Wrote tests for the forecast math (7 new tests; 69 passing in total) |
| Oct 23, 2026 | 0.5 | Added a "tech stack" section to the README and the Methodology page so the tools we use are clear to anyone |
| Oct 23, 2026 | 0.5 | Updated the README progress table and folder-structure section to match the current state of the project |
| Oct 24, 2026 | 1.0 | Wrote the neighbourhood grouping step: counts and a middle-point location for each neighbourhood, skipping coordinates outside Vancouver |
| Oct 24, 2026 | 1.0 | Added the grouping step: automatically put neighbourhoods with similar crime mixes together, so the map shows patterns instead of plain dots |
| Oct 25, 2026 | 1.5 | Built the Crime Map page in the app: filters, the interactive map with circles sized by count and colored by pattern group, hover details, and the group summary table |
| Oct 25, 2026 | 1.0 | Wrote tests for the map math and grouping, and fixed a bug where neighbourhoods with missing names crashed the page (61 tests passing) |
| Oct 26, 2026 | 0.5 | Walked through the map page from top to bottom with the demo in mind and updated the demo cheat sheet |
| Oct 27, 2026 | 0.5 | Recorded the screen video of the app for the mid-course demo |
| Oct 27, 2026 | 1.0 | Wrote the video script and split it into two halves - mine for the data and analysis, Shashank's for the security side |
| Oct 27, 2026 | 1.0 | Recorded the video |
| Oct 28, 2026 | 0.5 | Finalized the demo video with my narration and checked it plays correctly |
| Oct 28, 2026 | 0.5 | Edited the demo video - trimmed and arranged my half |
| Oct 28, 2026 | 0.5 | Joined my half with Shashank's half into the final demo video |
| Oct 28, 2026 | 0.5 | Prepared a spoken summary of my part of the project to present to the instructor |
| Oct 28, 2026 | 0.5 | Final preparation for the mid-course demonstration - went through the whole app flow and checked every page |
| Nov 10, 2026 | 0.5 | Installed the scikit-learn tool and added it to the project's tool list |
| Nov 10, 2026 | 2.5 | Built the crime-type guessing experiment: four models (logistic regression, decision tree, random forest, nearest neighbours) that try to tell crime types apart from time and place; trained on years up to 2024 and tested on 2025-2026 so the test is honest; compared time-only against time-plus-neighbourhood |
| Nov 10, 2026 | 0.5 | Wrote 8 new tests for the classification experiment (95 tests passing in total) |
| Nov 10, 2026 | 1.5 | Rebuilt the Machine Learning page with two tabs: the existing forecast and the new classification results with a model comparison table and a confusion chart |
| Nov 10, 2026 | 0.5 | Ran the full experiment and wrote plain-English explanations of the results (best model, most common mix-ups) into the page |
| Nov 10, 2026 | 0.5 | Updated the README and the Methodology page to describe the new classification work and its limits |
| Nov 16, 2026 | 1.0 | Read through the whole project to plan the integration phase: listed what is finished and what still needs tying together before the final report |
| Nov 17, 2026 | 1.5 | Went through the app page by page (Overview, Temporal, Statistical, Crime Map, Machine Learning) and noted anything inconsistent or unfinished |
| Nov 18, 2026 | 2.0 | Started the integration work: updated the Methodology page so it explains the whole pipeline - data, maps, statistics, and models - in one clear flow that matches the README |
| Nov 19, 2026 | 1.5 | Checked the analytics numbers in the app against the real dataset once more and made the Statistics and Machine Learning pages use the same test setup and the same honest wording about limits |
| Nov 20, 2026 | 2.0 | Tied my analytics work together with Shashank's security work into one coherent story (data, app, security, testing) and refreshed the README progress table for the integration phase |
| Nov 21, 2026 | 1.5 | Started the final report: pulled the key findings from the exploratory notebooks and the ML experiments and wrote the plain-English results summary for the analytics sections |
| Nov 22, 2026 | 0.5 | Planned the live-data simulation toggle after my instructor's feedback: a sidebar switch that merges the manually added incidents into the public dataset, so the app can show what it would look like if the data were live and changing |
| Nov 23, 2026 | 1.0 | Built the toggle: a sidebar switch that adds the manually added incidents to every analysis page (Overview, Temporal, Statistics, Crime Map, Machine Learning), with each record tagged as user-entered so it is never mixed in silently |
| Nov 24, 2026 | 1.0 | Wrote the merge step: turned each manually added record into the same shape as the public data (crime type, date, hour, neighbourhood, season) with a source marker, and handled entries that have no recorded hour honestly |
| Nov 25, 2026 | 0.5 | Wrote tests for the toggle merge and the fetch-all-records database change (109 tests passing in total) |
| Nov 26, 2026 | 0.5 | Updated the Overview and Machine Learning pages to show a clear "live-data simulation is ON" notice and the number of rows being analyzed, and explained the toggle in the Methodology page and the README |
| Nov 27, 2026 | 0.5 | Checked the whole app with the toggle on and off, then committed and pushed the work to GitHub |
| Nov 29, 2026 | 0.5 | Prepared Progress Report #4: the work-log table, the summary, the repo check-in list, and the AI-use section |
| Nov 29, 2026 | 0.5 | Added 30 demo incidents through the same checked path as the Add Incident form (validation, safe storage, audit log) so the live-data toggle has enough entries to show, and checked them in the app with the toggle on |
| Dec 2, 2026 | 1.5 | Added the batch import functionality to the app: incidents can now be added in batches from a CSV file instead of one by one, with every row going through the same checks as the single form |
| Dec 2, 2026 | 0.5 | Found and fixed a bug the batch demo uncovered: the new batch audit event was not allowed by the security check, so the import button would have failed after saving the rows; registered the event and added a test (122 tests passing) |
| Dec 2, 2026 | 0.5 | Reworded the live-data toggle and the app notices from "manually added incidents" to "entered incidents" so it reads more professionally |
| Dec 2, 2026 | 0.5 | Made a realistic demo CSV with 480 rows and imported it through the batch feature, then checked the difference it makes in the app with the toggle on (894,362 rows analyzed) |
| Dec 4, 2026 | 1.0 | Prepared the final defense slides: an 11-slide deck covering the problem, the product, and my data-analytics work, within the 5-minute slide limit |
| Dec 4, 2026 | 1.0 | Wrote the final demo plan with timings - which pages to show, the live-data toggle and batch import demos, and backup paths in case the instructor asks about parts I did not demo |
| Dec 4, 2026 | 1.0 | Prepared defense question-and-answer practice: likely questions about the machine learning honesty, statistics, data quality, privacy, and the incident-entry features, with short plain-English answers |
| Dec 4, 2026 | 0.5 | Rebuilt the defense slides around the client-problem-solution flow: project name, the Vancouver Police Department as the client, the three problems, how we solved them, and a side-by-side view of both members' contributions - 7 slides within the 5-minute limit |
| Dec 4, 2026 | 0.5 | Added the slides the final checklist requires: novelty, utility, the full framework and tech stack, challenges faced, and lessons learned - 12 slides in total, with plain-English speaker notes on every slide |
| Dec 4, 2026 | 1.0 | Took real screenshots of every page of the running app (overview, live-data toggle, temporal, map, machine learning, statistics, add incident, batch import) |
| Dec 4, 2026 | 1.0 | Wrote the User Instructions Guide with step-by-step usage and the screenshots, and saved it as a document and a PDF under DocumentsAndReports |
| Dec 4, 2026 | 0.5 | Expanded the README installation section: prerequisites, the three data-pipeline steps, how to run the app, the demo logins, and a link to the user guide |
