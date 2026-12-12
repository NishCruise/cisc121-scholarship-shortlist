# Scholarship Shortlist — Merge Sort Visualizer

**Live Demo:** [Open Live App on Render](https://scholarship-shortlist-visualizer.onrender.com)

---

## Step 1 — Choose a Problem and an Algorithm

I picked the **Scholarship Shortlist** problem. This problem takes a list of applicants and sorts them from high to low based on GPA, volunteer hours, and essay score. It calculates a final score from 0 to 100, displays the Top N list and a full ranking, and illustrates each step of the sort process via colours.

- **GPA Scale (40%):** `(gpa / 4.3) * 100`
- **Volunteer Hours (25%, capped at 150h):** `(min(volunteer_hours, 150) / 150) * 100` *(using `min` to enforce the 150h cap)*
- **Essay Score (35%):** `essay_score`
- **Final Score (100%):** `final_score = 0.40 × GPA_score + 0.35 × essay_score + 0.25 × volunteer_score`

**Algorithm of Choice:** Merge Sort

**Algorithm Reason:** Merge Sort always runs in `O(n log n)` time even if the list is already sorted, whereas Quick Sort can run in `O(n^2)` time in certain edge cases. Merge Sort also avoids instability around tied students where their order could be swapped unintentionally. Visualization of the sorting process is very straightforward using Merge Sort because the list division and merging phases can be easily shown in steps that are easy to follow.

**Pre-conditions:**
1. `N` (for Top N) must be a whole number where `1 <= N <= total applicants`.
2. Every student must have a name (`name.strip() != ""`).
3. `gpa`, `volunteer_hours`, and `essay_score` must all be numbers within their set bounds: no negative hours, GPA within `0.0–4.3`, and essay score between `0` and `100`.
4. At least 1 applicant is provided.

**Assumptions:** Each applicant has complete values that can be combined to output `final_score`. The list is small enough to process and follow step by step.

**Visualization:** During the sorting simulation, every applicant is shown as a labeled card displaying their name and final score:
- **Blue:** Left half being split or merged.
- **Red:** Right half being split or merged.
- **Yellow:** The two applicants being compared in the active step.
- **Green:** Sub-list merged into sorted order (high to low, with a clear **Top N cutoff line** once sorting finishes).
- **Gray:** Inactive applicants outside the active section.

---

## Step 2 — Plan Using Computational Thinking

**Data Types:**
- **Applicant Record:** `dict` with keys `name`, `gpa`, `volunteer_hours`, `essay_score`, and `final_score`.
- **Applicant List:** `list` containing applicant dictionaries.
- **Top N Cutoff:** `int`.
- **Simulation History:** `list` storing a snapshot copy of the applicant list at each moment, active index ranges, comparison indices, and a short caption.

**4 Pillars:**
- **Decomposition:** 5 tasks:
  1. Validate and collect inputs.
  2. Standardize scores.
  3. Split the list of applicants into 2 halves.
  4. Merge Sort the halves in high-to-low order while saving simulation history.
  5. Display the sort simulation, Top N shortlist, and full rankings.
- **Pattern Recognition:** Two actions repeat throughout the sort: halving sub-lists down to length 1, and comparing the front elements of two sorted halves to place the higher score next in the merged list.
- **Abstraction:**
  - *Visible to user:* Applicant names, final scores, left/right sub-list colours, active comparison colours, merged sections, Top N cutoff, and step captions.
  - *Hidden from user:* Call-stack frames, `i` and `j` pointers, temporary slice copies, and standardization calculations.
- **Algorithm / Program Design:**
  1. The user loads a preset dataset or edits applicants and enters `Top N` in the UI.
  2. The app checks all preconditions (showing an error banner without sorting if anything is invalid).
  3. Standardized scores are calculated out of 100.
  4. Merge Sort ranks the list in high-to-low order and saves each step.
  5. Gradio updates the visual steps, the Top N shortlist, the full ranked table, and a brief explanation of the cutoff.

**Flowchart:**

```mermaid
flowchart TD
    A[Open the Gradio app] --> B[Load sample list or enter applicants, and choose Top N]
    B --> C{Are the entries valid?}
    C -- No --> D[Show an error explaining what to fix]
    D --> B
    C -- Yes --> E[Calculate each final score out of 100]
    E --> F
    subgraph Merge Sort
        F[Split list into halves down to single applicants] --> G[Compare scores and merge highest first]
    end
    G --> H[Replay each saved step in the Gradio UI]
    H --> I[View Top N shortlist and full ranking]
```

---

## Step 3 — Algorithm Implementation (`sorter.py`)

All validation, scoring, and sorting logic lives in `sorter.py`:
- **`_to_valid_number()`** rejects missing values, booleans, text, `NaN`, and infinity.
- **`validate_and_score()`** checks all four preconditions, applies the 150-hour volunteer cap, and calculates each student's rounded `final_score` out of 100.
- **`merge_sort_with_steps()`** implements recursive Merge Sort from scratch (without Python's `sorted()` or `list.sort()`). It ranks from highest to lowest, preserves the original order on ties for stability, and saves a snapshot at every split, comparison, and merge so the UI can replay it.

---

## Step 4 — User Interface & How to Run (`app.py`)

`app.py` builds the interactive web interface using **Gradio** and imports the sorting functions directly from `sorter.py`.

### Project Files
- `sorter.py` — Input validation, score calculation, and step-recording Merge Sort.
- `app.py` — Gradio web interface, HTML card visualizer, presets, and playback controls.
- `requirements.txt` — Python dependency (`gradio`).
- `README.md` — Project plan, documentation, testing log, and screenshots.

### Run Locally
1. Install Python 3 and open the project folder in a terminal.
2. Install the required package:
   ```bash
   pip install -r requirements.txt
   ```
3. *(Optional)* Run the standalone sorting check:
   ```bash
   python sorter.py
   ```
4. Launch the Gradio app:
   ```bash
   python app.py
   ```
5. Open the local URL shown in the terminal (usually `http://127.0.0.1:7860`).

---

## Step 5 — Testing

I ran each of these checks locally in my browser using `app.py` to make sure the app sorts accurately and catches bad inputs.

| # | What I Tested | What I Did | What Should Happen | Result |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Stepping through the sort | Kept the 8-student sample (`Top N = 3`), clicked **Next ▶**, and dragged the slider | Each step updates the cards and text using the right colours: Blue (left half), Red (right half), Yellow (comparing), Green (merged), and Gray (inactive) | Pass |
| 2 | Final scores, 150h cap, and ties | Clicked **⏭ Final Result** on the 8-student sample (Aria has 200h; Maya and Noah are tied at 77.25) | Top 3 are Liam (96.50), Aria (93.01, capped at 150h), and Priya (88.24), followed by the `TOP 3 CUTOFF` line. After that: Devon (81.74), Maya (77.25) ahead of Noah (77.25), Sofia (70.25), and Ethan (65.67). The green box mentions the tie and the cap | Pass |
| 3 | `Top N` too high | Changed `Top N` to `99` and clicked **Run Merge Sort** | Shows a red error (`Input Error: Top N must be between 1 and 8.`) and does not sort | Pass |
| 4 | Decimal `Top N` | Changed `Top N` to `2.5` and clicked **Run Merge Sort** | Shows a red error (`Input Error: Top N must be a whole number.`) | Pass |
| 5 | GPA above 4.3 | Set `Top N` back to `3`, changed Liam's GPA (Row 2) to `4.9`, and clicked **Run Merge Sort** | Shows a red error (`Input Error: Row 2 (Liam): GPA must be between 0.0 and 4.3.`) | Pass |
| 6 | Blank name or text in a score | Deleted Maya's name (Row 1) **or** typed `abc` for an Essay Score, then clicked **Run Merge Sort** | Shows a red error asking for a name or a valid number without crashing the app | Pass |
| 7 | Only 1 student | Cleared the table, typed in 1 valid student, set `Top N = 1`, ran the sort, and clicked **⏭ Final Result** | Shows 2 steps total and says the list is already sorted | Pass |
| 8 | Random student list | Clicked **Randomize 6 Applicants**, then **Run Merge Sort** | Creates 6 new students and sorts them from highest to lowest | Pass |

### Bug I Fixed While Testing
When I first tried to open `app.py`, it crashed with an error saying the step slider's minimum had to be smaller than its maximum. Before a sort ran, the slider was set to go from `1` to `1`. Changing the maximum to `2` in both the starting setup and the error check (while keeping the slider locked) fixed the crash.

### Screenshots
- **Mid-sort comparison:**  
  ![Mid-sort comparison step](step-mid-sort.png)
- **Final ranking and Top N cutoff:**  
  ![Final sorted result with Top 3 cutoff](step-final-result.png)
- **Error message (`Top N = 99`):**  
  ![Input validation error banner](test-error-top-n.png)

---

## Author & AI Acknowledgment

- **Author:** Nishaan Singh Cruise — CISC 121, Queen's University
- **AI Use Disclosure (Level 4 — Full Assistance):** In accordance with the course's Level 4 AI policy for the project, I used Google Gemini (Google, 2026) in December 2026 to generate the Python implementation (`sorter.py`), the Gradio interface (`app.py`), and `requirements.txt`, draft and format sections of this README (Steps 3–5, setup commands, and Mermaid flowchart syntax), and help troubleshoot local setup, the Gradio slider error, and Render deployment configuration. I chose the problem, algorithm, scoring weights (4.3 GPA scale, 150-hour cap, 40/35/25 split), preconditions, and colour scheme, and I reviewed, ran, and tested the final application to verify accuracy.

### Reference

Google. (2026). *Gemini* [Large language model]. Retrieved December 11, 2026, from https://gemini.google.com/
