# Changelog

## [2.0.0](https://github.com/Julian52575/Big-3-Governed-Template/compare/1.1.0...2.0.0) (2027-01-01)


### ⚠ BREAKING CHANGES

* every recipe is renamed, e.g. `just up` is now `just dev_up` and `just sast` is now `just test_sast`.
* ./adapt.py is now ./adopt.py.

### Bug Fixes

* **backend:** update dependencies with known advisories ([#67](https://github.com/Julian52575/Big-3-Governed-Template/issues/67)) ([d25b1a8](https://github.com/Julian52575/Big-3-Governed-Template/commit/d25b1a88c41dcee4d3092e2dfe32ec926a0775b0))
* **github:** quote the environment description in the bug form ([deadfc2](https://github.com/Julian52575/Big-3-Governed-Template/commit/deadfc2598eab7e660f599bee9137f8099b7c23c))


### Documentation

* make the ai flag in pull requests optional ([25f019f](https://github.com/Julian52575/Big-3-Governed-Template/commit/25f019f4580b25a1d5e3c1b8faf765a95a5d0765))


### Code Refactoring

* prefix justfile recipes with dev_, doc_, test_ or other_ ([5021976](https://github.com/Julian52575/Big-3-Governed-Template/commit/5021976875a3aa58ba63dba6046e0970f5d5f981))
* rename adapt.py and its docs to adopt ([55c5d36](https://github.com/Julian52575/Big-3-Governed-Template/commit/55c5d36bd5423828b4a3f2aac92a55b989fa40f4))

## [1.1.0](https://github.com/Julian52575/Big-3-Governed-Template/compare/1.0.0...1.1.0) (2026-12-13)


### Features

* **githooks:** refuse shadow 3-way merges between open PRs ([3c1b0f7](https://github.com/Julian52575/Big-3-Governed-Template/commit/3c1b0f79782000ccb90b4a49438a789fa3cc0004))
* **governance:** squash-only merges on all branches, PR title and commit details as message ([7dfa261](https://github.com/Julian52575/Big-3-Governed-Template/commit/7dfa26165836c195e91dc2385a0cd862bbb89df8))
* **nix:** warn when the nix store or podman storage exceeds 10 GiB ([ed6a601](https://github.com/Julian52575/Big-3-Governed-Template/commit/ed6a6011ef24b08cc4313952cd337d63bee63fd8))


### Bug Fixes

* **just:** fall back to docker when podman is not installed ([#49](https://github.com/Julian52575/Big-3-Governed-Template/issues/49)) ([88bbde5](https://github.com/Julian52575/Big-3-Governed-Template/commit/88bbde5b5e8372dc8d320ce0224199f141aa1009))
* publish the proxy on port 3000 and print the app URL ([#45](https://github.com/Julian52575/Big-3-Governed-Template/issues/45)) ([4b4a446](https://github.com/Julian52575/Big-3-Governed-Template/commit/4b4a4462c79d83d0a13e1e48150830b1afb7bf86))


### Performance Improvements

* **nix:** check store size with nix path-info instead of du ([f04a6d7](https://github.com/Julian52575/Big-3-Governed-Template/commit/f04a6d7d08e52e68d9271e553fd5877a4a411cce))


### Documentation

* **adapt-report:** add feedback template, README and first two reports ([8d01a90](https://github.com/Julian52575/Big-3-Governed-Template/commit/8d01a90d877787eec2da0235f2c6352b095fb4e5))
* add a generic security policy ([#36](https://github.com/Julian52575/Big-3-Governed-Template/issues/36)) ([4c46ba4](https://github.com/Julian52575/Big-3-Governed-Template/commit/4c46ba4ec1cd75f159621c0f690fec9b91610a61))
* add a searchable glossary ([#33](https://github.com/Julian52575/Big-3-Governed-Template/issues/33)) ([33535d7](https://github.com/Julian52575/Big-3-Governed-Template/commit/33535d7eb8ad3db3e7cf0e7b5ca6af32e4f7b586))
* add Google Chrome's Modern Web Guidance as a submodule ([#35](https://github.com/Julian52575/Big-3-Governed-Template/issues/35)) ([60e860c](https://github.com/Julian52575/Big-3-Governed-Template/commit/60e860c13669209fcaf89519bb6028847204f70f))
* add OpenAPI reference with a Swagger UI and a drift check ([#47](https://github.com/Julian52575/Big-3-Governed-Template/issues/47)) ([5b7c476](https://github.com/Julian52575/Big-3-Governed-Template/commit/5b7c47690b30c1a520fcf0e17f498c0205c61de1))
* add the MIT licence, credit line and README badges ([#34](https://github.com/Julian52575/Big-3-Governed-Template/issues/34)) ([e1da53f](https://github.com/Julian52575/Big-3-Governed-Template/commit/e1da53f1a510086b280bafa2f45e04f073b383db))
* **agents:** use PEP 350 codetags for actionable comments ([e96d915](https://github.com/Julian52575/Big-3-Governed-Template/commit/e96d915740faf0e80292934655ec939e72b1397b))
* **contributing:** allow single direct commits to main on solo projects ([7f10bb5](https://github.com/Julian52575/Big-3-Governed-Template/commit/7f10bb58aba3c22b4bbac52e4bfd884dac112ed3))
* document lightweight codetags for every contributor ([#32](https://github.com/Julian52575/Big-3-Governed-Template/issues/32)) ([e0c693d](https://github.com/Julian52575/Big-3-Governed-Template/commit/e0c693d6d3f3faa7fbe198984fbaf06fdc8940db))

## 1.0.0 (2026-10-26)


### Features

* add adapt.py, a guided script to adapt a new repository ([#19](https://github.com/Julian52575/Big-3-Governed-Template/issues/19)) ([2cfa03e](https://github.com/Julian52575/Big-3-Governed-Template/commit/2cfa03e599c1c0580a07a9d27afe70378a6f523a))
* **doc:** ai usage disclaimer ([d0b4bc8](https://github.com/Julian52575/Big-3-Governed-Template/commit/d0b4bc854cdc633343bf30f534e6a5373c9535b1))
* **governance:** add branch ruleset and one-shot apply script ([4ca5c66](https://github.com/Julian52575/Big-3-Governed-Template/commit/4ca5c660a1610ddad15bf9daaa3116efbb8fe91a))
* **governance:** added issues templates and auto create labels in apply-governance.sh ([fb34f35](https://github.com/Julian52575/Big-3-Governed-Template/commit/fb34f3598bc7c08ff0919112e09303978995b242))
* **governance:** enforce Conventional Commits in git hook and CI ([aa2b74c](https://github.com/Julian52575/Big-3-Governed-Template/commit/aa2b74cf37a266b72ef95c83781a2aaff8fcee16))
* import tooling from other projects and review the template ([#18](https://github.com/Julian52575/Big-3-Governed-Template/issues/18)) ([241edf8](https://github.com/Julian52575/Big-3-Governed-Template/commit/241edf8d8d24bee37b74388fc18c53ccd0b7ee00))
* **just:** add compose-diagnostic, a shareable stack diagnostic ([#22](https://github.com/Julian52575/Big-3-Governed-Template/issues/22)) ([304767c](https://github.com/Julian52575/Big-3-Governed-Template/commit/304767c14980718d25ff84ee85f8c382855f000d))
* **openssf:** auto badge update workflow ([#10](https://github.com/Julian52575/Big-3-Governed-Template/issues/10)) ([6872caa](https://github.com/Julian52575/Big-3-Governed-Template/commit/6872caa9f1a7f89eae857db7b56b5be845f06601))


### Bug Fixes

* **debt issue template:** rewrote 1st section to include dependency management ([389a994](https://github.com/Julian52575/Big-3-Governed-Template/commit/389a9940804223ff230213c4f5a253be182821a8))
* **governance:** ai usage checkbox in PR ([f7a8ab5](https://github.com/Julian52575/Big-3-Governed-Template/commit/f7a8ab52f4124dd0205aab30dacfc756376af350))


### Documentation

* **governance:** add pull request template ([#2](https://github.com/Julian52575/Big-3-Governed-Template/issues/2)) ([d0b52ef](https://github.com/Julian52575/Big-3-Governed-Template/commit/d0b52ef013d4858a6fbf868c99d1759f13855020))
* **governance:** add pull request template requiring a linked issue ([ebde5c5](https://github.com/Julian52575/Big-3-Governed-Template/commit/ebde5c596b858ba545cdf3984d7b986914dec144))
* **governance:** document the issue templates in the readme ([0364409](https://github.com/Julian52575/Big-3-Governed-Template/commit/0364409974e3defa10f8639732f0a9f0c1b08afe))
* **governance:** document the pull request template in the readme ([6b7eb01](https://github.com/Julian52575/Big-3-Governed-Template/commit/6b7eb01122de7222879f4283dca69dc699d6c591))
* rename Adapt-Readme.md to README-ADAPT.md, move SCORECARD.md under .sast/openssf/ ([7012c2c](https://github.com/Julian52575/Big-3-Governed-Template/commit/7012c2c16122b88b8e24ed4bb97dac04598c7df7))
* split AGENTS.md by repository, add Windows requirements, troubleshooting folder ([#20](https://github.com/Julian52575/Big-3-Governed-Template/issues/20)) ([e990b5b](https://github.com/Julian52575/Big-3-Governed-Template/commit/e990b5b4e517c459e9041399c910423c5278118f))
