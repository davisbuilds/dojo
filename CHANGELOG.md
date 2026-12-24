# Changelog

## [0.3.3](https://github.com/davisbuilds/dojo/compare/dojo-cli-v0.3.2...dojo-cli-v0.3.3) (2026-12-24)


### Bug Fixes

* **gen-skill-docs:** reject unbalanced INCLUDE markers ([3156818](https://github.com/davisbuilds/dojo/commit/3156818b9f26bfc58fcb89eb81b9f4181d49fd0b))
* **gen-skill-docs:** reject unbalanced INCLUDE markers ([#179](https://github.com/davisbuilds/dojo/issues/179)) ([b3dd268](https://github.com/davisbuilds/dojo/commit/b3dd268642dd28548bfaafc7456ed0223405f183))

## [0.3.2](https://github.com/davisbuilds/dojo/compare/dojo-cli-v0.3.1...dojo-cli-v0.3.2) (2026-12-16)


### Bug Fixes

* **hooks:** block quoted and indirect pushes to protected branches ([ae72e62](https://github.com/davisbuilds/dojo/commit/ae72e6205fb746bba9393f08c8303fb642ec8d6c))
* **hooks:** block quoted refs and --repo pushes to protected branches ([#175](https://github.com/davisbuilds/dojo/issues/175)) ([23184df](https://github.com/davisbuilds/dojo/commit/23184dfc20d01e0cefe9793165d77f072fe09430))
* **hooks:** honor quoting inside substitutions and wrapper positions ([dbe0fba](https://github.com/davisbuilds/dojo/commit/dbe0fba11f1a1a60acbf7043aa0b6b4bace8d28f))
* **hooks:** lex shell quoting in the push guard ([c665161](https://github.com/davisbuilds/dojo/commit/c6651613f75d58836c68daa04d024d7eaae73e93))
* **hooks:** skip heredoc bodies and comments in the push guard lexer ([018a797](https://github.com/davisbuilds/dojo/commit/018a79756c63c26f68257c0c0e68bd30c0a4e087))
* **profiles:** preserve interactive evidence and baseline freshness ([6d7c22e](https://github.com/davisbuilds/dojo/commit/6d7c22ed39dd04572c3a4fe243e4137fbd363c09))
* **profiles:** preserve interactive evidence and baseline freshness ([#170](https://github.com/davisbuilds/dojo/issues/170)) ([506b420](https://github.com/davisbuilds/dojo/commit/506b420167bb20962a92afd5a125f3e8837ef78d))
* **profiles:** recognize an empty Codex selected catalog ([5bc345f](https://github.com/davisbuilds/dojo/commit/5bc345f27452cd972f1ac650c394a9b88ec293d3))
* **profiles:** recognize an empty Codex selected catalog ([#167](https://github.com/davisbuilds/dojo/issues/167)) ([26a6176](https://github.com/davisbuilds/dojo/commit/26a6176bbc7539e7ea2cc3383df5adde68207d53))
* **skill-evals:** compare skill versions from the merge base ([04dee2c](https://github.com/davisbuilds/dojo/commit/04dee2c6877fded684bd090f9a91ec95e80e8ccb))
* **skill-evals:** compare skill versions from the merge base ([#174](https://github.com/davisbuilds/dojo/issues/174)) ([4894944](https://github.com/davisbuilds/dojo/commit/4894944b1c2d5193fe3bf811e7f864b71b2359bf))
* **skill-standardizer:** keep the installer exclusive to Claude globally ([68ade6f](https://github.com/davisbuilds/dojo/commit/68ade6fb828a0aac8d8123a7c88372655e1680f9))
* **skill-standardizer:** keep the installer exclusive to Claude globally ([#172](https://github.com/davisbuilds/dojo/issues/172)) ([6d2f990](https://github.com/davisbuilds/dojo/commit/6d2f9908fdcf077e4e037c8633943db216d38a93))

## [0.3.1](https://github.com/davisbuilds/dojo/compare/dojo-cli-v0.3.0...dojo-cli-v0.3.1) (2026-12-03)


### Bug Fixes

* **catalog:** let independent skill bumps merge cleanly ([6305dd0](https://github.com/davisbuilds/dojo/commit/6305dd0d872dfd019e863cad8ea3ce6d366dc2e0))
* **catalog:** let independent skill bumps merge cleanly ([#158](https://github.com/davisbuilds/dojo/issues/158)) ([e8e42ae](https://github.com/davisbuilds/dojo/commit/e8e42aeb1bb155bc0b4c99cd900d2d6556b46bcc))
* **hooks:** keep apostrophes from hiding later commands ([9c326bd](https://github.com/davisbuilds/dojo/commit/9c326bd210a4fd4583fce8cdc44a2a079ce74e70))
* **hooks:** skip include globs that zsh cannot expand ([d45dfbc](https://github.com/davisbuilds/dojo/commit/d45dfbc3576e32cecb3d1f5f92fe4144e5511d63))
* **hooks:** warn on unquoted include globs and zsh colon modifiers ([0c8650c](https://github.com/davisbuilds/dojo/commit/0c8650c34901ad49de612fb48ee1539141e191e8))
* **hooks:** warn on unquoted include globs and zsh colon modifiers ([#161](https://github.com/davisbuilds/dojo/issues/161)) ([5a3eb52](https://github.com/davisbuilds/dojo/commit/5a3eb52b6dadc637b856bb5aa6df683eb8278904))
* **profiles:** collect current Codex catalogs without stale fallback ([9edd536](https://github.com/davisbuilds/dojo/commit/9edd536fc558f0321eb6f867132c9d291cadf2d7))
* **profiles:** collect current Codex catalogs without stale fallback ([#160](https://github.com/davisbuilds/dojo/issues/160)) ([e8daa28](https://github.com/davisbuilds/dojo/commit/e8daa2839ab7cc1a2b74bf6905bcbac803452838))
* **profiles:** preserve drift baseline across rollback ([3af92ea](https://github.com/davisbuilds/dojo/commit/3af92ea37eb0ca42ce793295cf02b64ac6a69d6b))
* **profiles:** preserve drift baseline across rollback ([#165](https://github.com/davisbuilds/dojo/issues/165)) ([1d3d721](https://github.com/davisbuilds/dojo/commit/1d3d7210a58547aebca4ad3376d0c5365988eb7a))
* **profiles:** report Claude unresolved entries beyond the bundled count ([518a970](https://github.com/davisbuilds/dojo/commit/518a9701c226ffc8f2fd672961a4db98253bb81c))
* **profiles:** report Claude unresolved entries beyond the bundled count ([#163](https://github.com/davisbuilds/dojo/issues/163)) ([c6edebf](https://github.com/davisbuilds/dojo/commit/c6edebf6bfa5a417578a80e234bafa6193171cac))

## [0.3.0](https://github.com/davisbuilds/dojo/compare/dojo-cli-v0.2.0...dojo-cli-v0.3.0) (2026-11-26)


### Features

* **skill-standardizer:** support global-gemini (~/.gemini/config/skills) root ([134b3ed](https://github.com/davisbuilds/dojo/commit/134b3ed36f85331e485837c0d161f650c1fd96b7))
* **skill-standardizer:** support global-gemini (~/.gemini/config/skills) root ([#150](https://github.com/davisbuilds/dojo/issues/150)) ([c8ac26d](https://github.com/davisbuilds/dojo/commit/c8ac26d8b380dea5a49ec6654d236e739c5a0537))


### Bug Fixes

* **skill-evals:** require dated changelog entries with bullets ([c88037b](https://github.com/davisbuilds/dojo/commit/c88037b38a2f38dab589245b2079c3f968381274))
* **skill-evals:** require dated changelog entries with bullets ([#153](https://github.com/davisbuilds/dojo/issues/153)) ([1edfe6f](https://github.com/davisbuilds/dojo/commit/1edfe6f0df015ea2ae222959b1746ec4264b2754))
* **skill-standardizer:** preserve concrete secondary sources referenced by primary symlinks ([458e567](https://github.com/davisbuilds/dojo/commit/458e5677c248a2e17d5b3e8dcccb84d83941672d))
* **skill-standardizer:** repair canonical drift during primary promotion ([ca4c28f](https://github.com/davisbuilds/dojo/commit/ca4c28f47adc04a92f1239d818061aaa53c71b72))

## [0.2.0](https://github.com/davisbuilds/dojo/compare/dojo-cli-v0.1.0...dojo-cli-v0.2.0) (2026-11-23)


### ⚠ BREAKING CHANGES

* retire Vercel skills and shipping profile ([#125](https://github.com/davisbuilds/dojo/issues/125))
* Vercel skill paths and the shipping overlay are removed. Coordinate managed consumer links and declarations before merging and syncing.

### Features

* **cli:** add catalog discovery, runtime info, and version flags ([cc57a88](https://github.com/davisbuilds/dojo/commit/cc57a884f721e6948d295c7144bacd37bbf4dd22))
* **cli:** add discovery commands and automated tooling releases ([#105](https://github.com/davisbuilds/dojo/issues/105)) ([264e87c](https://github.com/davisbuilds/dojo/commit/264e87c76028386b3487a3ec830bf309fe75f6d0))
* **cli:** add focused skill checks and Codex exposure inspection ([25c14c1](https://github.com/davisbuilds/dojo/commit/25c14c12d6f5f888556eed9178a01e034628661c))
* **cli:** add focused skill checks and Codex exposure inspection ([#100](https://github.com/davisbuilds/dojo/issues/100)) ([aa9012a](https://github.com/davisbuilds/dojo/commit/aa9012a5f55982925fcc11707116cfa70990edb6))
* **cli:** make dojo directly available on PATH ([#104](https://github.com/davisbuilds/dojo/issues/104)) ([ffa7bc7](https://github.com/davisbuilds/dojo/commit/ffa7bc7aa53b5f1989882adda7f5bb567f8d4eb8))
* **cli:** support a symlinked dojo command with checkout environment selection ([794d9a8](https://github.com/davisbuilds/dojo/commit/794d9a88e9f6d2228f8d78b825c37c55b4948aae))
* **links:** validate local Markdown heading fragments ([197ebc2](https://github.com/davisbuilds/dojo/commit/197ebc2039af37656bac18cc90e537075670b3a2))
* **links:** validate local Markdown heading fragments ([#120](https://github.com/davisbuilds/dojo/issues/120)) ([ff4d31e](https://github.com/davisbuilds/dojo/commit/ff4d31e27688a0d580fef41a0864e10dd7be0fc6))
* **profiles:** let the machine drift check read Codex Desktop sessions on request ([08dd4c0](https://github.com/davisbuilds/dojo/commit/08dd4c0af495ca65cf7b09fa0f3bf6e725eb578b))
* **standardizer:** report installed skill version deltas ([e5a06ad](https://github.com/davisbuilds/dojo/commit/e5a06ad7064176cedb3bc154cf8189bff9bb2719))
* **standardizer:** report installed skill version deltas ([#122](https://github.com/davisbuilds/dojo/issues/122)) ([6739192](https://github.com/davisbuilds/dojo/commit/67391920c7f8161ce637d7e69ee7bd1c4fb6d305))


### Bug Fixes

* **catalog:** preserve literal text in embedded skill data ([e9ced05](https://github.com/davisbuilds/dojo/commit/e9ced05e9d94fb1e5402835849b2811208e8009e))
* **catalog:** preserve literal text; add frontend edge-case guidance and centralize credits ([#126](https://github.com/davisbuilds/dojo/issues/126)) ([c330233](https://github.com/davisbuilds/dojo/commit/c3302338f5fc8760198a2d9e1152ce15b8593a2f))
* **cli:** classify exposure against the selected catalog ([5ab593f](https://github.com/davisbuilds/dojo/commit/5ab593f9315fa0a7e60d36bb551d2c20e6234181))
* **cli:** compare installed skill content through directory links ([3ca8e04](https://github.com/davisbuilds/dojo/commit/3ca8e0418580b3815067cb83c172024d4da9d848))
* **cli:** compare installed skill content through directory links ([#101](https://github.com/davisbuilds/dojo/issues/101)) ([e6591e9](https://github.com/davisbuilds/dojo/commit/e6591e938d711004542691b98bedb4231121040c))
* **hooks:** block forced and HEAD pushes to a protected branch ([fbe0905](https://github.com/davisbuilds/dojo/commit/fbe09059eecab1133942cb6fa8b102bfef7920d6))
* **hooks:** block forced and HEAD pushes to a protected branch ([#136](https://github.com/davisbuilds/dojo/issues/136)) ([4585209](https://github.com/davisbuilds/dojo/commit/4585209cfc4bf0c94138061e98a007ce784afb6a))
* **hooks:** select the checkout environment independently of harness PATH ([d1ae579](https://github.com/davisbuilds/dojo/commit/d1ae57972f232c24bd47558586e362b6672c0c9c))
* **hooks:** validate specs and plans written by absolute path ([9e4598c](https://github.com/davisbuilds/dojo/commit/9e4598c4758efed1b797d322fb2f7117317d5fbc))
* **hooks:** validate specs and plans written by absolute path ([#135](https://github.com/davisbuilds/dojo/issues/135)) ([e551482](https://github.com/davisbuilds/dojo/commit/e5514827387ecc3ed0b77d7805f78f1a339d9d25))
* **hooks:** warn about rg -r only when the flag belongs to rg ([1f34b65](https://github.com/davisbuilds/dojo/commit/1f34b65f3584c273fff3232e65a67f1de2bf27a8))
* **hooks:** warn about rg -r only when the flag belongs to rg ([#138](https://github.com/davisbuilds/dojo/issues/138)) ([2726ee4](https://github.com/davisbuilds/dojo/commit/2726ee4bc47e02c2a4c2363e15254ae0585475dd))
* **links:** address final heading-fragment review findings ([492656b](https://github.com/davisbuilds/dojo/commit/492656b22df55c09de22b90c3d629b5e70d53bac))
* **links:** address six final heading-fragment review findings ([#121](https://github.com/davisbuilds/dojo/issues/121)) ([aeea176](https://github.com/davisbuilds/dojo/commit/aeea1764b31e78ec17a6ddaf68abe40dd53a7a00))
* **links:** align heading and container boundaries ([049cb1e](https://github.com/davisbuilds/dojo/commit/049cb1e47b80213ce0bc5d9355ac63aa9e9735ce))
* **links:** correct setext and underscore boundary handling ([e3b2190](https://github.com/davisbuilds/dojo/commit/e3b2190461ea648e527e19d6c7553fb46dbcca78))
* **links:** distinguish code and preceding heading blocks ([438323e](https://github.com/davisbuilds/dojo/commit/438323e0817ccce60b650de50eff9112f54da5b2))
* **links:** exclude code examples and uncertain reference headings ([eecf2c9](https://github.com/davisbuilds/dojo/commit/eecf2c95cffbc754874492ed8f473dc54faab5e8))
* **links:** handle quoted fences and encoded anchors ([6b2f15c](https://github.com/davisbuilds/dojo/commit/6b2f15cc923eb53852e5d81d48b83bed50604530))
* **links:** handle reviewed Markdown edge cases ([8605525](https://github.com/davisbuilds/dojo/commit/860552515892a50b2d42483ddd0466a89616ea84))
* **links:** preserve fence boundaries and literal link syntax ([8e2eb94](https://github.com/davisbuilds/dojo/commit/8e2eb94d25ae47a665c97246c256b1d7dbc50cbb))
* **links:** respect comment and container boundaries ([ab52168](https://github.com/davisbuilds/dojo/commit/ab52168a96e8176b7ff52d1bf1f4c9a9feaefd57))
* **profiles:** retain the standalone creator on Codex ([e280d0b](https://github.com/davisbuilds/dojo/commit/e280d0b508786d1ead02af60cc12326e02011337))
* **profiles:** retain the standalone creator on Codex ([#109](https://github.com/davisbuilds/dojo/issues/109)) ([fbb5c7e](https://github.com/davisbuilds/dojo/commit/fbb5c7e7d515c7576d8b50f34fddc7b25198b360))
* **standardizer:** decode single-line YAML version scalars ([d11a05d](https://github.com/davisbuilds/dojo/commit/d11a05dceec320dc45a3b2c4a7a3146b5676f00b))
* **standardizer:** parse version keys and compare large versions ([e86bd05](https://github.com/davisbuilds/dojo/commit/e86bd05b1f3b48848fe452c8f49a9bcee848c39a))
* **standardizer:** preserve equal normalized prerelease ordering ([0ef16c7](https://github.com/davisbuilds/dojo/commit/0ef16c71a454863269920d9b0b5eeb074bd931f3))


### Refactoring

* retire Vercel skills and shipping profile ([bf4f529](https://github.com/davisbuilds/dojo/commit/bf4f52929e096d0251c14247c1011273bc9617ac))
* retire Vercel skills and shipping profile ([#125](https://github.com/davisbuilds/dojo/issues/125)) ([80ed0fb](https://github.com/davisbuilds/dojo/commit/80ed0fb24391c462c09fb03f3e8ffbe9a5e1124e))

## Dojo CLI and tooling changelog

Release Please maintains consumer-facing CLI/tooling release notes here.
Individual skill versions and changelogs remain in `skills/<name>/`.

The initial `0.1.0` metadata is a bootstrap baseline; it does not imply a
historical release. Published releases will appear below.
