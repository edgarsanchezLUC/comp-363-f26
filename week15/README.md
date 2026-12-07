# Week 15: Final assignment

The final assignment has two parts: a technical part and a reflection in
which you propose your final course grade.

## Due dates

| What | Due |
|---|---|
| Part 1: technical | **Sunday 12/6, 11:59 PM** |
| Part 2: final grade reflection | **Monday 12/7, 11:00 AM** |

The reflection is due at the official end time of this course's final
exam, if we were sitting for one. We are not: there is no in-class final
exam.

If you prefer, you may turn in the technical part **at the same time as
your reflection**, by 11:00 AM on Monday 12/7.

There are **two Sakai assignments** for this final week: **Part 1** for
the technical work and **Part 2** for the reflection. Submit each part to
its own assignment, even if you turn them in at the same time.

## Part 1: Technical, a prompt for cycle detection with Kahn's algorithm

For the technical part, I don't want to see code you wrote. I want to see
a prompt: **write one heck of a prompt for your favorite AI system**, and
submit the prompt along with what the AI produced.

The task for your prompt: use **Kahn's algorithm** to detect cycles in a
directed graph. We worked through it in class on Friday 10/30 (see the
summary I emailed after that class): in-degrees come from the column
sums of the adjacency matrix, and we traced the algorithm by hand on an
8-vertex graph with source 0 and sink 5. You may also have used it in
[Week 11, Part B](../week11/README.md#part-b--is-the-graph-really-acyclic).
The idea: repeatedly remove a vertex whose in-degree is 0, along with its
outgoing edges. If every vertex gets removed, the graph is acyclic and
the removal order is a topological order. If the algorithm gets stuck
with vertices left over, each of them still has an incoming edge, and
the graph has a cycle.

Your prompt must get the AI to produce a Python program,
`kahn_cycles.py`, that:

1. **Takes a graph in our usual form:** an adjacency matrix
   (`list[list[int]]`) where `graph[u][v]` is nonzero when there is an
   edge from `u` to `v`. The input must come back unchanged.
2. **Runs Kahn's algorithm, not another method.** No depth-first search,
   no library graph functions. In-degrees are computed once (column
   sums) and then decreased as vertices are removed, rather than
   recomputed from scratch each round. Vertices ready to be removed wait
   in a queue.
3. **Reports the result:** whether the graph is acyclic; if it is, a
   topological order; if it is not, the vertices left over when the
   algorithm got stuck.
4. **Finds an actual cycle** when there is one, as a list of vertices
   such as `[0, 2, 4, 1, 0]`. A hint for your prompt: every left-over
   vertex has an incoming edge from another left-over vertex, so walking
   backwards along those edges must eventually repeat a vertex.
5. **Tests itself** with `unittest`, on at least: an empty graph; a
   single vertex; two or more acyclic graphs, one with more than one
   source and one with more than one sink; a self-loop; a reciprocal pair
   (`u → v` and `v → u`); a longer cycle such as `0 → 2 → 4 → 1 → 0`; a
   cycle that does not include vertex 0; a graph with an acyclic part and
   a cyclic part; and the two large graphs from Week 11,
   [`test_graphs.py`](../week11/test_graphs.py), which are acyclic. Every
   reported cycle must be checked: each consecutive pair must really be
   an edge, and the list must start and end at the same vertex.
6. **Follows our rules:** standard library only; every function has a
   docstring and exactly one `return`; readable code you can explain
   line by line.

A strong prompt leaves the AI no room to guess. Specify before you
prompt, as in Week 12: decide the awkward cases yourself (an empty graph,
a self-loop, several cycles at once) and put your decisions in the
prompt. Ask for a plan before code. Then run what the AI gives you and
read it. If it is wrong, or misses anything above, refine your prompt and
try again.

### What to submit for Part 1

Upload to the **Part 1** assignment in Sakai:

- `prompt.txt`, a plain text file with your prompt. If you refined it
  over several tries, include each one, in order. This is the work being
  evaluated.
- `kahn_cycles.py`, the program the AI produced from your final prompt.

## Part 2: Final reflection and grade proposal


As with the midterm reflection, your
grade in this course is not added up from scores on individual
assignments. You propose it, based on your own honest account of how you
engaged with the course, and I review it. This essay is that account for
the whole term.

Write your reflection as a single essay, not a checklist, of roughly
200–400 words. Cover each of the areas below with specific detail: not
just a number, but what that number says about how you engaged with the
course. Submit it to the **Part 2** assignment in Sakai by
**11:00 AM on Monday 12/7**, the official end time of this course's
final exam.

### What to cover

**Attendance.** How many class meetings did you miss this term, and how
does that compare with the course attendance policy?
If you missed meetings, say why in as much or as little detail as you
are comfortable sharing, and how you made up what you missed.

Count your absences the way the policy does:

- Arriving 5 or more minutes late, or leaving 5 or more minutes early,
  counts as a missed class.
- Absences the university classifies as excused do not count. Letting me
  know ahead of time is appreciated, but it does not make an absence
  excused.

The policy allows about 10% of class meetings, roughly five sessions in
our Monday/Wednesday/Friday schedule. For your proposal, that means:

- **5 or fewer absences** are within the policy.
- **6–10 absences** (more than 10% of meetings) have a serious impact on
  your final grade and **cannot justify an A**.
- **11 or more absences** (more than a quarter of meetings) **result in
  an F**.

**Homework submission.** How many assignments did you submit, and how
many, if any, did you miss? Include Part 1 of this final assignment. If
you missed one, what happened, and did you try to catch up even without
credit for it?

**Adherence to feedback.** This is the heart of how ungrading works in
this course: progress is measured by whether the issues identified in
feedback on one assignment show up again in the next. Look back over all
the feedback you received this term. Did you make the same mistake,
technical or otherwise, more than once? Be specific about which issue,
and whether you changed how you worked in response.

**Time spent outside class.** Roughly how many hours per week, outside
of class meetings, did you spend on this course: reading, practicing,
working on assignments? Was that consistent from week to week, or did it
vary? If you are not sure, say so rather than guessing a number that
sounds better.

**Class participation and engagement.** This area carries particular
weight. Showing up is not the same as taking part. Describe, with
specific examples, how you:

- **asked questions**, in class or outside it, when something was not
  clear;
- **offered to answer questions**, especially when you were not sure you
  had the exact right answer;
- **showed active participation**: following along, contributing to
  discussions and live coding, and staying engaged rather than
  distracted by your phone, laptop or other activities.

If your participation was not what you hoped, say so honestly.

**Since the midterm.** Reread your midterm reflection. Where did you
start the term, where are you now, and how well did you meet the
expectations set at the beginning of the course? If your midterm
reflection included a plan to improve, did you follow it?

**The course in the age of AI (optional, but I would value it).** How
do you think this course should change now that AI can write the code?
What should we keep, drop or add, and how should your work be evaluated?
You may answer here, in a separate email, or in your course evaluation.

### Proposing your final grade

Based on your answers above, propose a final course grade of **A, B, C,
D or F**. Your proposal must respect the attendance policy: with 6–10
absences you cannot propose an A, and 11 or more absences mean an F,
whatever the rest of your reflection says.
Within those limits, weigh class participation and engagement heavily.

If your term was a mix, doing well in some areas and not in
others, say so plainly and propose the grade that best reflects the
overall picture, with your reasoning. As with every reflection in this
course, your proposal is a starting point for my own determination, not
a final grade.

**End your reflection with this exact statement, filling in the
blank:**

> For the reasons above, I propose that my final course grade is ___
