# Submission checklist

The course requirements below come from Week 14 lecture slides 15–19. The
presentation and demo together take at most **10 minutes**, followed by **5
minutes of questions**.

## Team registration · 2 December 2026

- [ ] By **19:00**, confirm that your team is in the combined team allocation
  PDF posted to the Telegram chat. The list needs the team name and every
  member's Innopolis University email. Teams have five members. A smaller
  team is allowed only if no willing students are available to join.
- [ ] Confirm who will submit the presentation, operate the demo, and change
  repository visibility after the submission deadline.

## Submit to Moodle · 3 December 2026 before 08:50

- [ ] Title slide has the team name and actual names. The responsibilities
  slide lists all members, their contributions and any inactive members.
- [ ] Include an algorithm explanation, benchmark results, **Pros & Cons**,
  **Future Work**, and the link to the source repository.
- [ ] Include a slide on external contributions with actual team names. It
  credits the benchmark cases, reference baselines and evaluator, and credits
  the original map and playback visualizer separately.
- [ ] Report completeness, distance and longest van time. Put the case or
  corpus, seed and effort next to the numbers. Label the reference Greedy as
  *evaluator routing* when using its row.
- [ ] Open the exported `TeamName.PDF`. Check the link, the slide order and the
  readability of benchmark labels and units at presentation size.
- [ ] One team member submits `TeamName.PDF` to Moodle by **08:50**.

The slides say GitLab. The repository records that the team was told GitHub
is also accepted. If using that approval, include the
[project repository](https://github.com/velvetlayering/itaihackathon) in the
submitted PDF.

## Rehearse before the defense

- [ ] Start `main` on the defense laptop using the [README](../README.md).
  Run `python -m pytest` and
  `python -m unittest discover -s benchmarks -p 'test_*.py'`.
- [ ] Run the [live closure demo](defense_guide.md#live-demonstration).
  `edge_single_transfer` changes from **2.00 km / 4.0 min** to
  **3.40 km / 8.0 min** with one reroute and stays complete.
- [ ] Save the backup case, solution and reroute log. Rehearse the scripted
  `edge_closure_detour` case (**4.90 km / 8.0 min**, one reroute).
- [ ] Have each member rehearse their contribution and one technical answer.
  Check the speaker handoffs and leave time for the prototype demo.

## Repository access and arrival · 3 December 2026

- [ ] Keep the source repository **private until 08:50**.
- [ ] After 08:50, the repository owner makes it **public**. Check before the
  defense that a signed-out browser can open the same link as in the PDF.
- [ ] By **10:30**, check the assigned queue and room. Defenses start at
  **11:00**. Every member must attend in person unless officially excused
  with proof from DoE.
