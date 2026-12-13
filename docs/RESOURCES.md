# Resources

External references, vendored as git submodules under `docs/external/`.
Fetch them with `git submodule update --init`.

| Resource | Where | Use it for |
| -------- | ----- | ---------- |
| [Modern Web Guidance](https://github.com/GoogleChrome/modern-web-guidance) (Google Chrome, Apache-2.0) | [`external/google-chrome-modern-web-guidance/`](external/google-chrome-modern-web-guidance/) | current web platform best practices, for people and coding agents |

A repository created with *Use this template* may not carry the submodule over.
If the folder is missing, add it again:

```bash
git submodule add https://github.com/GoogleChrome/modern-web-guidance docs/external/google-chrome-modern-web-guidance
```
