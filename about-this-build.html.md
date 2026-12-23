# About this build

This documentation was built on **2026-12-23 15:40 UTC** from commit 41488ea on branch master, for **ho 0.0.18** (from pyproject.toml).

#### WARNING
The documentation and the package may be misaligned:

- The documented version (0.0.18) is behind the latest release on PyPI (0.0.19): `pip install ho` gives newer code than these docs describe.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 41488ea0b1e0ddb4a20f3a4c71aab25b61c9924a |
| Branch              | master                                   |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/i2mint/ho             |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | i2mint/ho                                                                     |
| Run          | 51371414884                                                                   |
| Ref          | refs/heads/master                                                             |
| Event commit | 41488ea0b1e0ddb4a20f3a4c71aab25b61c9924a (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.28  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                             |
|---------------|-----------------------------|
| theme         | auto (Sphinx theme shibuya) |
| accent        | #555f00                     |
| api_generator | autosummary                 |
| ignore        | tests/, scrap/, examples/   |
| agent_outputs | true                        |
| aggregates    | md                          |
| ai_artifacts  | true                        |

## Package on PyPI

Latest release: 0.0.19, newer than the documented version (0.0.18).

## Reproduce

```bash
git clone https://github.com/i2mint/ho && cd ho
git checkout 41488ea0b1e0ddb4a20f3a4c71aab25b61c9924a
pip install "epythet==0.2.28"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
