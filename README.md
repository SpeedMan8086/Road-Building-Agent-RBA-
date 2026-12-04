# Road-Building-Agent-RBA-
This is the Road Building Agent (RBA) Repository, where all code relative to the development of my RBA will be made, tested and posted.

## Development workflow

The initial workflow uses Python 3.12 and only the Python standard library.
No dependencies or environment install scripts are required.

From the repository root, run:

```sh
python -m unittest discover -s tests -v
```

On Windows, `py -3.12 -m unittest discover -s tests -v` can also be used.
The smoke test verifies standard-library imports and a temporary UTF-8 JSON file
round trip; it does not implement or validate road-building behavior.

Develop and test changes in the isolated Codex Cloud sandbox, commit to a feature
branch, and open a pull request against `main`. The `Python smoke check` GitHub
Actions workflow runs the same command on Linux and Windows with Python 3.12 for
pull requests to `main` and pushes to `main`. Review the checks before merging.

Windows and Blender are the eventual production target. RBA behavior, Blender
integration, third-party dependencies, and environment install scripts remain
deferred until their requirements are defined.
