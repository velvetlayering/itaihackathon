# Submission checklist

The slides ask for a GitLab link. The team was told that **GitHub is also accepted**, so we submit
this GitHub repository and do not move it.

The rule about access stays the same: **private until the deadline, public after it**. The deadline
is 3 December 2026, 08:50.

## Before the deadline

- [ ] The feature branch is merged into `main`.
- [ ] A fresh clone of `main` starts with the commands from `README.md`.
- [ ] `python -m pytest` passes.
- [ ] `python -m unittest discover -s benchmarks -p "test_*.py"` passes. It also checks that the
      benchmark files did not change.
- [ ] The v2 closure demo shows 4.90 km, 8.00 min and a reroute on both laptops.
- [ ] The repository is still **private**. Open its link without signing in: GitHub must show a
      404 page.
- [ ] The PDF contains the link to the repository.
- [ ] The PDF has all required slides: responsibilities, algorithms, pros & cons, future work,
      benchmark results, repository link, and extra functionality from other teams.
- [ ] The slide about other teams names the team that created the benchmark.
- [ ] One member submits `TeamName.PDF` to Moodle.

## After 08:50 on 3 December

- [ ] The owner opens **Settings > General > Danger Zone > Change repository visibility** and makes
      the repository **public**. Do it before the defenses start at 11:00.
- [ ] Open the link in a private browser window without signing in.

Everything in the repository becomes public, including the full commit history with the names and
email addresses of the authors. Check this before you change the visibility.
