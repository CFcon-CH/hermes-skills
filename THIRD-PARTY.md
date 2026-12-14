# Third-party material

This repository includes skills adapted from [Matt Pocock's skills repository](https://github.com/mattpocock/skills), pinned to commit `84fdeffd12f2ee307994d1eb6feb48173b6e0502`. They reached this repository through Kherep, where they were first adapted, and were then adapted again for Hermes Agent.

| Skill | Upstream source | License | Copyright |
| --- | --- | --- | --- |
| `skills/domain-modeling` | `skills/engineering/domain-modeling` | MIT | Copyright (c) 2026 Matt Pocock |
| `skills/codebase-design` | `skills/engineering/codebase-design` | MIT | Copyright (c) 2026 Matt Pocock |
| `skills/improve-codebase-architecture` | `skills/engineering/improve-codebase-architecture` | MIT | Copyright (c) 2026 Matt Pocock |

Changes made in Kherep and in this repository: the architecture skill's entry point routes to the `grill` skill, the skills carry Hermes frontmatter and a "When to use" section, and references to subagents and skill loading name the Hermes `delegate_task` and `skill_view` tools. Retain the following upstream MIT notice with copies and adaptations.

## MIT license notice

```
MIT License

Copyright (c) 2026 Matt Pocock

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
