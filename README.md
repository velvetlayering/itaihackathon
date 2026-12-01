# itaihackathon (add description later)

## how to start working.

in the terminal of your choice, go to the directory you want this repo to be in.
execute these commands:

```bash
git clone https://github.com/velvetlayering/itaihackathon.git
cd itaihackathon
git rev-parse --show-object-format
git pull
git switch main
```

if:

- the terminal prints `sha256`,
- `git pull` goes through,
- `git switch main` goes through,

you are ready to go.

## how to contribute.

do not push directly to `main`. all changes must go through a pull request. there are no restrictions on the contents of the pull requests.

first, make sure your local `main` branch is up to date:

```bash
git switch main
git pull origin main
```

create a new branch for your changes:

```bash
git switch -c your-branch-name
```

make your changes, then commit and push them:

```bash
git add .
git commit -m "describe your changes"
git push -u origin your-branch-name
```

on github, open a pull request from your branch into `main`. you can merge your own pull
request; no approval is required.

before starting another task, switch back to `main` and pull the latest changes:

```bash
git switch main
git pull origin main
```
