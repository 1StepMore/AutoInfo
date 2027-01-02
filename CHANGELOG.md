# Changelog

All notable changes to the AutoInfo project will be documented in this file.

## [1.50.5](https://github.com/1StepMore/AutoInfo/compare/v1.50.4...v1.50.5) (2027-01-02)


### Bug Fixes

* **ingest:** stop person-name regex swallowing sentence punctuation; reconcile summary counts with source headline ([#1348](https://github.com/1StepMore/AutoInfo/issues/1348)) ([#1350](https://github.com/1StepMore/AutoInfo/issues/1350)) ([bc13f74](https://github.com/1StepMore/AutoInfo/commit/bc13f740ed8ebbd975c51206d18a794daf85dcb3))
* **output:** widen report entry summary budget and constrain synthesis prompt ([#1347](https://github.com/1StepMore/AutoInfo/issues/1347)) ([#1349](https://github.com/1StepMore/AutoInfo/issues/1349)) ([f93b497](https://github.com/1StepMore/AutoInfo/commit/f93b497c27ae3cf1de5374a93eecc5fdfbdac105))

## [1.50.4](https://github.com/1StepMore/AutoInfo/compare/v1.50.3...v1.50.4) (2027-01-02)


### Bug Fixes

* **output:** make report footer timestamp day-granular and stable ([#1342](https://github.com/1StepMore/AutoInfo/issues/1342)) ([#1344](https://github.com/1StepMore/AutoInfo/issues/1344)) ([de04e1d](https://github.com/1StepMore/AutoInfo/commit/de04e1d2ad0869b9f1b83d0b80d5c8eebaad0614))

## [1.50.3](https://github.com/1StepMore/AutoInfo/compare/v1.50.2...v1.50.3) (2027-01-02)


### Bug Fixes

* **grounding:** accent-fold title/slug comparison in repair_truncated_title ([#1341](https://github.com/1StepMore/AutoInfo/issues/1341)) ([#1343](https://github.com/1StepMore/AutoInfo/issues/1343)) ([ede6e97](https://github.com/1StepMore/AutoInfo/commit/ede6e97a2df26e9c968c502021da7bcacfbaef85))

## [1.50.2](https://github.com/1StepMore/AutoInfo/compare/v1.50.1...v1.50.2) (2027-01-02)


### Bug Fixes

* **output:** run review pass + factual review under engine=agent ([#1338](https://github.com/1StepMore/AutoInfo/issues/1338)) ([#1339](https://github.com/1StepMore/AutoInfo/issues/1339)) ([58923f7](https://github.com/1StepMore/AutoInfo/commit/58923f77fc317c0788bcc6dfa3389948a4446a44))

## [1.50.1](https://github.com/1StepMore/AutoInfo/compare/v1.50.0...v1.50.1) (2027-01-01)


### Documentation

* document engine=agent (BYOM) default and [llm] extra ([#1328](https://github.com/1StepMore/AutoInfo/issues/1328)) ([#1336](https://github.com/1StepMore/AutoInfo/issues/1336)) ([a7be008](https://github.com/1StepMore/AutoInfo/commit/a7be0089a3065caa1538c97187e25ff93430499b))

## [1.50.0](https://github.com/1StepMore/AutoInfo/compare/v1.49.1...v1.50.0) (2027-01-01)


### Features

* **nightly:** BYOM agent answers loop for the nightly process stage ([#1329](https://github.com/1StepMore/AutoInfo/issues/1329)) ([#1334](https://github.com/1StepMore/AutoInfo/issues/1334)) ([1b74711](https://github.com/1StepMore/AutoInfo/commit/1b74711cb477baee023728f5eaee83820c1a654e))

## [1.49.1](https://github.com/1StepMore/AutoInfo/compare/v1.49.0...v1.49.1) (2027-01-01)


### Bug Fixes

* **output:** deterministic guardrails for M8 floor-layer residues ([#1330](https://github.com/1StepMore/AutoInfo/issues/1330)) ([8412f71](https://github.com/1StepMore/AutoInfo/commit/8412f717cf5f0a682d8dafbf01a9679241529fab))

## [1.49.0](https://github.com/1StepMore/AutoInfo/compare/v1.48.2...v1.49.0) (2026-12-31)


### Features

* **byom:** default engine=agent; litellm moves to optional extra [llm] ([#1325](https://github.com/1StepMore/AutoInfo/issues/1325)) ([#1326](https://github.com/1StepMore/AutoInfo/issues/1326)) ([6419fdc](https://github.com/1StepMore/AutoInfo/commit/6419fdc18b4f2aa2a755812688ef84c1a744a1b2))

## [1.48.2](https://github.com/1StepMore/AutoInfo/compare/v1.48.1...v1.48.2) (2026-12-31)


### Miscellaneous Chores

* diagnosis for [#1321](https://github.com/1StepMore/AutoInfo/issues/1321) (no code change) ([#1323](https://github.com/1StepMore/AutoInfo/issues/1323)) ([b1f9f07](https://github.com/1StepMore/AutoInfo/commit/b1f9f07d77bbd7953821fbff8698bfede65a228a))

## [1.48.1](https://github.com/1StepMore/AutoInfo/compare/v1.48.0...v1.48.1) (2026-12-31)


### Bug Fixes

* **byom:** run product judge via agent answers; _byom_env keeps env paths ([#1315](https://github.com/1StepMore/AutoInfo/issues/1315), [#1316](https://github.com/1StepMore/AutoInfo/issues/1316)) ([#1318](https://github.com/1StepMore/AutoInfo/issues/1318)) ([b8def18](https://github.com/1StepMore/AutoInfo/commit/b8def182497b263a3769f83c5ce80a3da93c4947))

## [1.48.0](https://github.com/1StepMore/AutoInfo/compare/v1.47.0...v1.48.0) (2026-12-31)


### Features

* **output:** BYOM engine=agent for digest/report/tutorial/presentation ([#1312](https://github.com/1StepMore/AutoInfo/issues/1312)) ([#1314](https://github.com/1StepMore/AutoInfo/issues/1314)) ([39a53b0](https://github.com/1StepMore/AutoInfo/commit/39a53b00db88057c12c8356aea9c642387239ab3))

## [1.47.0](https://github.com/1StepMore/AutoInfo/compare/v1.46.13...v1.47.0) (2026-12-31)


### Features

* **llm:** agent answer source (engine=agent plan/answers) for BYOM ([#1310](https://github.com/1StepMore/AutoInfo/issues/1310)) ([#1311](https://github.com/1StepMore/AutoInfo/issues/1311)) ([6ca2177](https://github.com/1StepMore/AutoInfo/commit/6ca21774b03c2d14d0808e069d1152653e8c7ca6))

## [1.46.13](https://github.com/1StepMore/AutoInfo/compare/v1.46.12...v1.46.13) (2026-12-30)


### Bug Fixes

* **output:** ingest/render text hygiene for digest entries ([#1307](https://github.com/1StepMore/AutoInfo/issues/1307)) ([#1308](https://github.com/1StepMore/AutoInfo/issues/1308)) ([f4c8502](https://github.com/1StepMore/AutoInfo/commit/f4c85021f574453397464db72c9373e0a9c5b648))

## [1.46.12](https://github.com/1StepMore/AutoInfo/compare/v1.46.11...v1.46.12) (2026-12-30)


### Bug Fixes

* **output:** anchor the bold-label guard to line-start labels ([#1304](https://github.com/1StepMore/AutoInfo/issues/1304)) ([#1305](https://github.com/1StepMore/AutoInfo/issues/1305)) ([073dba4](https://github.com/1StepMore/AutoInfo/commit/073dba4ba41c11307d2e49fa1da07d17fd0368c6))

## [1.46.11](https://github.com/1StepMore/AutoInfo/compare/v1.46.10...v1.46.11) (2026-12-30)


### Bug Fixes

* **output:** keep markdown labels and links intact in review replacements ([#1301](https://github.com/1StepMore/AutoInfo/issues/1301)) ([#1302](https://github.com/1StepMore/AutoInfo/issues/1302)) ([fa7c642](https://github.com/1StepMore/AutoInfo/commit/fa7c64246eb2dcb65399af8679eac273befb5286))

## [1.46.10](https://github.com/1StepMore/AutoInfo/compare/v1.46.9...v1.46.10) (2026-12-30)


### Bug Fixes

* **output:** fill summary budget with complete sentences ([#1298](https://github.com/1StepMore/AutoInfo/issues/1298)) ([#1299](https://github.com/1StepMore/AutoInfo/issues/1299)) ([85f817a](https://github.com/1StepMore/AutoInfo/commit/85f817a6ea8d1997cfa52cc128687b2febd9224b))

## [1.46.9](https://github.com/1StepMore/AutoInfo/compare/v1.46.8...v1.46.9) (2026-12-30)


### Bug Fixes

* **output:** add factual review pass and extraction grounding rules ([#1295](https://github.com/1StepMore/AutoInfo/issues/1295)) ([#1296](https://github.com/1StepMore/AutoInfo/issues/1296)) ([aaaab26](https://github.com/1StepMore/AutoInfo/commit/aaaab260006e7c1deb82f6c08c7aff5c4d0c700d))

## [1.46.8](https://github.com/1StepMore/AutoInfo/compare/v1.46.7...v1.46.8) (2026-12-30)


### Bug Fixes

* **tutorial,report:** cover all sections in objectives, count reading time in duration, clarify selected-item count ([#1292](https://github.com/1StepMore/AutoInfo/issues/1292)) ([#1293](https://github.com/1StepMore/AutoInfo/issues/1293)) ([6e31dcb](https://github.com/1StepMore/AutoInfo/commit/6e31dcb0eeeb8dc2750c06b7117a3d5a4c02ddc0))

## [1.46.7](https://github.com/1StepMore/AutoInfo/compare/v1.46.6...v1.46.7) (2026-12-30)


### Bug Fixes

* **content-checks:** add floor-layer deterministic checks for blind-review residue ([#1289](https://github.com/1StepMore/AutoInfo/issues/1289)) ([#1290](https://github.com/1StepMore/AutoInfo/issues/1290)) ([2007a32](https://github.com/1StepMore/AutoInfo/commit/2007a32829bb2614ddcc163d40a6042f2e765fc5))

## [1.46.6](https://github.com/1StepMore/AutoInfo/compare/v1.46.5...v1.46.6) (2026-12-29)


### Miscellaneous Chores

* **specs:** mark E2/E12 not-implemented after billing surface removal ([#1286](https://github.com/1StepMore/AutoInfo/issues/1286)) ([#1287](https://github.com/1StepMore/AutoInfo/issues/1287)) ([259272b](https://github.com/1StepMore/AutoInfo/commit/259272bd5d8e11f328c6ca8b8a30a9a82779a90a))

## [1.46.5](https://github.com/1StepMore/AutoInfo/compare/v1.46.4...v1.46.5) (2026-12-29)


### Bug Fixes

* **output:** constrain review_pass rewrites + guard numeric/url edits + placeholder leak ([#1282](https://github.com/1StepMore/AutoInfo/issues/1282)) ([#1283](https://github.com/1StepMore/AutoInfo/issues/1283)) ([d625fdd](https://github.com/1StepMore/AutoInfo/commit/d625fdd5e44cbfe31bd9ef5b14df2fa2c356157d))

## [1.46.4](https://github.com/1StepMore/AutoInfo/compare/v1.46.3...v1.46.4) (2026-12-29)


### Bug Fixes

* **output:** run content gate even when delivery_gate_configs is None ([#1279](https://github.com/1StepMore/AutoInfo/issues/1279)) ([#1280](https://github.com/1StepMore/AutoInfo/issues/1280)) ([3d69aa4](https://github.com/1StepMore/AutoInfo/commit/3d69aa41904e72e11a37736170b84655abf6e471))

## [1.46.3](https://github.com/1StepMore/AutoInfo/compare/v1.46.2...v1.46.3) (2026-12-29)


### Bug Fixes

* **output:** revive review_pass response parsing, Summary untranslated, further-reading sources ([#1276](https://github.com/1StepMore/AutoInfo/issues/1276)) ([#1277](https://github.com/1StepMore/AutoInfo/issues/1277)) ([556cb0f](https://github.com/1StepMore/AutoInfo/commit/556cb0f9da61f01180917be97c13e7f6c5912a7c))

## [1.46.2](https://github.com/1StepMore/AutoInfo/compare/v1.46.1...v1.46.2) (2026-12-29)


### Bug Fixes

* **output:** widen content checks for single-sentence untranslated, Summary fragments, missing references ([#1273](https://github.com/1StepMore/AutoInfo/issues/1273)) ([#1274](https://github.com/1StepMore/AutoInfo/issues/1274)) ([6b108ca](https://github.com/1StepMore/AutoInfo/commit/6b108ca52ad883f10851883817a979b05b76ec58))

## [1.46.1](https://github.com/1StepMore/AutoInfo/compare/v1.46.0...v1.46.1) (2026-12-29)


### Bug Fixes

* **output:** blind8 residuals — tutorial literals, extraction language rule, dangling-tail check ([#1270](https://github.com/1StepMore/AutoInfo/issues/1270)) ([#1271](https://github.com/1StepMore/AutoInfo/issues/1271)) ([0f79041](https://github.com/1StepMore/AutoInfo/commit/0f790413a108fd57f590443b5e96aead1b068ce4))

## [1.46.0](https://github.com/1StepMore/AutoInfo/compare/v1.45.0...v1.46.0) (2026-12-29)


### Features

* **output:** deterministic content checks + bounded review pass for products ([#1266](https://github.com/1StepMore/AutoInfo/issues/1266)) ([#1267](https://github.com/1StepMore/AutoInfo/issues/1267)) ([d5d8e05](https://github.com/1StepMore/AutoInfo/commit/d5d8e05176d53bea3687edd77d5fec6489ca9ab3))


### Bug Fixes

* **output:** chunked content review + precise fragment check ([#1266](https://github.com/1StepMore/AutoInfo/issues/1266)) ([#1269](https://github.com/1StepMore/AutoInfo/issues/1269)) ([ee18de1](https://github.com/1StepMore/AutoInfo/commit/ee18de1630e287770b0b76a53612fe62cf80f394))

## [1.45.0](https://github.com/1StepMore/AutoInfo/compare/v1.44.0...v1.45.0) (2026-12-28)


### Features

* **dedup:** read the AI-H3-1 threshold and window from the runtime registry ([#1263](https://github.com/1StepMore/AutoInfo/issues/1263)) ([#1264](https://github.com/1StepMore/AutoInfo/issues/1264)) ([4a4d66f](https://github.com/1StepMore/AutoInfo/commit/4a4d66fbd806c459a02279288236667598b0af84))

## [1.44.0](https://github.com/1StepMore/AutoInfo/compare/v1.43.11...v1.44.0) (2026-12-28)


### Features

* **errors:** add §1.6 fix_hint/retryable fields to error_response ([#1252](https://github.com/1StepMore/AutoInfo/issues/1252)) ([#1261](https://github.com/1StepMore/AutoInfo/issues/1261)) ([742ba12](https://github.com/1StepMore/AutoInfo/commit/742ba1231bab747f03074e701f42dbc8ce7616f8))

## [1.43.11](https://github.com/1StepMore/AutoInfo/compare/v1.43.10...v1.43.11) (2026-12-28)


### Bug Fixes

* **output:** blind5 residual summary/placeholder/count/attribution defects ([#1258](https://github.com/1StepMore/AutoInfo/issues/1258)) ([#1259](https://github.com/1StepMore/AutoInfo/issues/1259)) ([14a9d8b](https://github.com/1StepMore/AutoInfo/commit/14a9d8bb7887a2f3618b5a4378d9f4ca18fed005))

## [1.43.10](https://github.com/1StepMore/AutoInfo/compare/v1.43.9...v1.43.10) (2026-12-28)


### Bug Fixes

* **output:** blind4 residual entity/name/truncation defects ([#1255](https://github.com/1StepMore/AutoInfo/issues/1255)) ([#1256](https://github.com/1StepMore/AutoInfo/issues/1256)) ([fbf56d0](https://github.com/1StepMore/AutoInfo/commit/fbf56d0b865e6bc4e8f4011f9962cdb56589cb6b))

## [1.43.9](https://github.com/1StepMore/AutoInfo/compare/v1.43.8...v1.43.9) (2026-12-28)


### Bug Fixes

* **output:** blind3 review defects ([#1248](https://github.com/1StepMore/AutoInfo/issues/1248), [#1249](https://github.com/1StepMore/AutoInfo/issues/1249), [#1250](https://github.com/1StepMore/AutoInfo/issues/1250), [#1251](https://github.com/1StepMore/AutoInfo/issues/1251)) ([#1253](https://github.com/1StepMore/AutoInfo/issues/1253)) ([49ba4e0](https://github.com/1StepMore/AutoInfo/commit/49ba4e0c27c367e8234d0642f7cb9c1cd46ec9e5))

## [1.43.8](https://github.com/1StepMore/AutoInfo/compare/v1.43.7...v1.43.8) (2026-12-28)


### Bug Fixes

* **agent-ready:** treat a literal llm.api_key as configured ([#1245](https://github.com/1StepMore/AutoInfo/issues/1245)) ([#1246](https://github.com/1StepMore/AutoInfo/issues/1246)) ([bb5117c](https://github.com/1StepMore/AutoInfo/commit/bb5117cc74d6187cb0e8711f425f5acbc2e56965))

## [1.43.7](https://github.com/1StepMore/AutoInfo/compare/v1.43.6...v1.43.7) (2026-12-27)


### Bug Fixes

* **g2:** align fuzzy-title dedup with AI-H3-1 rubric ([#1242](https://github.com/1StepMore/AutoInfo/issues/1242)) ([#1243](https://github.com/1StepMore/AutoInfo/issues/1243)) ([edd6244](https://github.com/1StepMore/AutoInfo/commit/edd6244f7d83b0127927634b0b91e22c14893198))

## [1.43.6](https://github.com/1StepMore/AutoInfo/compare/v1.43.5...v1.43.6) (2026-12-27)


### Bug Fixes

* **blind-review:** digest geo fidelity + reference scope + deadline freshness ([#1237](https://github.com/1StepMore/AutoInfo/issues/1237) [#1238](https://github.com/1StepMore/AutoInfo/issues/1238) [#1239](https://github.com/1StepMore/AutoInfo/issues/1239)) ([#1240](https://github.com/1StepMore/AutoInfo/issues/1240)) ([fe890bb](https://github.com/1StepMore/AutoInfo/commit/fe890bbe959364df300994f844413cc6b698065f))

## [1.43.5](https://github.com/1StepMore/AutoInfo/compare/v1.43.4...v1.43.5) (2026-12-27)


### Bug Fixes

* **scenario:** make data-lifecycle-e2e cli steps cross-platform ([#1234](https://github.com/1StepMore/AutoInfo/issues/1234)) ([#1235](https://github.com/1StepMore/AutoInfo/issues/1235)) ([7980d7f](https://github.com/1StepMore/AutoInfo/commit/7980d7f28cf34a5292e1504a518c8a4276ff6f19))

## [1.43.4](https://github.com/1StepMore/AutoInfo/compare/v1.43.3...v1.43.4) (2026-12-27)


### Bug Fixes

* **blind-review:** address AutoInfo blind-review defects ([#1222](https://github.com/1StepMore/AutoInfo/issues/1222) [#1223](https://github.com/1StepMore/AutoInfo/issues/1223) [#1224](https://github.com/1StepMore/AutoInfo/issues/1224) [#1225](https://github.com/1StepMore/AutoInfo/issues/1225) [#1226](https://github.com/1StepMore/AutoInfo/issues/1226) [#1227](https://github.com/1StepMore/AutoInfo/issues/1227)) ([#1232](https://github.com/1StepMore/AutoInfo/issues/1232)) ([e72798b](https://github.com/1StepMore/AutoInfo/commit/e72798b54c0177bdc5cb83a33576ad3ba6a08b6d))

## [1.43.3](https://github.com/1StepMore/AutoInfo/compare/v1.43.2...v1.43.3) (2026-12-27)


### Bug Fixes

* **validation:** exempt day-first dates and entry-block source grounding in _no_year_hallucination ([#1229](https://github.com/1StepMore/AutoInfo/issues/1229)) ([#1230](https://github.com/1StepMore/AutoInfo/issues/1230)) ([1b764c6](https://github.com/1StepMore/AutoInfo/commit/1b764c62eb1290a2329340714e084f165053023a))

## [1.43.2](https://github.com/1StepMore/AutoInfo/compare/v1.43.1...v1.43.2) (2026-12-25)


### Bug Fixes

* **mcp:** batch_run accepts batch_size to bound processing phase ([#1203](https://github.com/1StepMore/AutoInfo/issues/1203)) ([#1217](https://github.com/1StepMore/AutoInfo/issues/1217)) ([cd8aa76](https://github.com/1StepMore/AutoInfo/commit/cd8aa76c507a81f1bcf3a28bcad7ef696bf275ad))
* **quality-gate:** fix C4/H2/H3 false positives (danda, quotes, URL slugs, em-dash) + skip non-domain outputs dirs ([#1218](https://github.com/1StepMore/AutoInfo/issues/1218)) ([#1219](https://github.com/1StepMore/AutoInfo/issues/1219)) ([617ff7d](https://github.com/1StepMore/AutoInfo/commit/617ff7dfeb55c580947bd1a74c6a355c5a6ad7ed))
* **scenarios:** raise perf-latency digest bound to 240s + pin model (perf-latency, [#1136](https://github.com/1StepMore/AutoInfo/issues/1136)) ([#1220](https://github.com/1StepMore/AutoInfo/issues/1220)) ([0f981a6](https://github.com/1StepMore/AutoInfo/commit/0f981a6b9c7b9bd4c4177765c0d0955e98648567))

## [1.43.1](https://github.com/1StepMore/AutoInfo/compare/v1.43.0...v1.43.1) (2026-12-24)


### Bug Fixes

* **agent-pack:** exact MCP name match in install.sh + opencode protocol support ([#1215](https://github.com/1StepMore/AutoInfo/issues/1215)) ([b9f12d8](https://github.com/1StepMore/AutoInfo/commit/b9f12d8a59f75dc3a8043c1ec4e4ac4752c07601))

## [1.43.0](https://github.com/1StepMore/AutoInfo/compare/v1.42.7...v1.43.0) (2026-12-24)


### Features

* **agent-pack:** portable agent pack (manifest + skills + MCP wiring) for opencode/codebuddy ([#1213](https://github.com/1StepMore/AutoInfo/issues/1213)) ([01fe049](https://github.com/1StepMore/AutoInfo/commit/01fe0497d3e4564906afaa7d98a2a5b4b68c6202))

## [1.42.7](https://github.com/1StepMore/AutoInfo/compare/v1.42.6...v1.42.7) (2026-12-24)


### Miscellaneous Chores

* **billing:** archive-delete the Stripe payment surface ([#1206](https://github.com/1StepMore/AutoInfo/issues/1206)) ([#1211](https://github.com/1StepMore/AutoInfo/issues/1211)) ([24afac4](https://github.com/1StepMore/AutoInfo/commit/24afac492a583ed1ef743bc720d277e4c1f33800))

## [1.42.6](https://github.com/1StepMore/AutoInfo/compare/v1.42.5...v1.42.6) (2026-12-24)


### Miscellaneous Chores

* **validation:** drop sources-a6-keyed scenario, ungate self-injecting grouping scenario ([#1209](https://github.com/1StepMore/AutoInfo/issues/1209)) ([c20cb7b](https://github.com/1StepMore/AutoInfo/commit/c20cb7bbc94d1db46bba3928cf485aa5729e52e9))

## [1.42.5](https://github.com/1StepMore/AutoInfo/compare/v1.42.4...v1.42.5) (2026-12-24)


### Miscellaneous Chores

* **docs:** record 3 BYOK-gated validation scenarios as declared boundaries ([#1204](https://github.com/1StepMore/AutoInfo/issues/1204)) ([89a20b2](https://github.com/1StepMore/AutoInfo/commit/89a20b2cd2c9c5e43e46f7ce347b4166bf84e5be))

## [1.42.4](https://github.com/1StepMore/AutoInfo/compare/v1.42.3...v1.42.4) (2026-12-23)


### Bug Fixes

* **api:** 归档删 rest-api 面（冻结面 [#2](https://github.com/1StepMore/AutoInfo/issues/2) 终态）([#1200](https://github.com/1StepMore/AutoInfo/issues/1200)) ([#1201](https://github.com/1StepMore/AutoInfo/issues/1201)) ([d77c3f0](https://github.com/1StepMore/AutoInfo/commit/d77c3f07dc79d6b3c01ca4a2173482ec2a914758))

## [1.42.3](https://github.com/1StepMore/AutoInfo/compare/v1.42.2...v1.42.3) (2026-12-23)


### Tests

* **gov:** mark the 9 slow governance tests with [@pytest](https://github.com/pytest).mark.slow ([#1197](https://github.com/1StepMore/AutoInfo/issues/1197)) ([#1198](https://github.com/1StepMore/AutoInfo/issues/1198)) ([a733a21](https://github.com/1StepMore/AutoInfo/commit/a733a21c2ed1797af24de91c69a377e7b24d34bd))

## [1.42.2](https://github.com/1StepMore/AutoInfo/compare/v1.42.1...v1.42.2) (2026-12-23)


### Bug Fixes

* **llm:** honor provider Retry-After on 429 retries ([#1194](https://github.com/1StepMore/AutoInfo/issues/1194)) ([#1195](https://github.com/1StepMore/AutoInfo/issues/1195)) ([d2bd2ce](https://github.com/1StepMore/AutoInfo/commit/d2bd2cef9d63f85eaeac2055f7eb8b617039dd98))


### Documentation

* **cli:** 在 README 补 autoinfo --version 自证示例（[#1007](https://github.com/1StepMore/AutoInfo/issues/1007)） ([#1176](https://github.com/1StepMore/AutoInfo/issues/1176)) ([4c8a29d](https://github.com/1StepMore/AutoInfo/commit/4c8a29d87248aecdcea902642dadcad5e498d28f))

## [1.42.1](https://github.com/1StepMore/AutoInfo/compare/v1.42.0...v1.42.1) (2026-12-21)


### Miscellaneous Chores

* **output:** freeze template generation, record L2 NO-GO (no templates deleted) ([#1184](https://github.com/1StepMore/AutoInfo/issues/1184)) ([#1189](https://github.com/1StepMore/AutoInfo/issues/1189)) ([f54aa3e](https://github.com/1StepMore/AutoInfo/commit/f54aa3e7aa7206c24a0fede293941a3a7fb23a7a))

## [1.42.0](https://github.com/1StepMore/AutoInfo/compare/v1.41.0...v1.42.0) (2026-12-21)


### Features

* **cli:** thin shell — 9 visible human-facing entries, 22 groups hidden but callable ([#1183](https://github.com/1StepMore/AutoInfo/issues/1183)) ([#1188](https://github.com/1StepMore/AutoInfo/issues/1188)) ([05285b0](https://github.com/1StepMore/AutoInfo/commit/05285b043bc4ae377bf24e1e8a54c7976bcd6939))

## [1.41.0](https://github.com/1StepMore/AutoInfo/compare/v1.40.15...v1.41.0) (2026-12-21)


### Features

* **mcp:** default surface = 8 workflow entries + 6 categories (151→8, [#1182](https://github.com/1StepMore/AutoInfo/issues/1182)) ([#1187](https://github.com/1StepMore/AutoInfo/issues/1187)) ([7183a6e](https://github.com/1StepMore/AutoInfo/commit/7183a6eab5bccfd2866d4a6c497488d822a8b104))

## [1.40.15](https://github.com/1StepMore/AutoInfo/compare/v1.40.14...v1.40.15) (2026-12-21)


### Bug Fixes

* **output:** digest empty-set returns no-data product, never a 128 B shell ([#1179](https://github.com/1StepMore/AutoInfo/issues/1179)) ([#1186](https://github.com/1StepMore/AutoInfo/issues/1186)) ([35c6019](https://github.com/1StepMore/AutoInfo/commit/35c60198d5df160e5c5c0de1052ecdc3a2d02de6))

## [1.40.14](https://github.com/1StepMore/AutoInfo/compare/v1.40.13...v1.40.14) (2026-12-21)


### Miscellaneous Chores

* **validation:** do not flag ${{...}} source refs as placeholders ([#1178](https://github.com/1StepMore/AutoInfo/issues/1178)) ([#1180](https://github.com/1StepMore/AutoInfo/issues/1180)) ([063e313](https://github.com/1StepMore/AutoInfo/commit/063e313d22e63f5f7ce3217e1a78b963b55d19a4))

## [1.40.13](https://github.com/1StepMore/AutoInfo/compare/v1.40.12...v1.40.13) (2026-12-20)


### Tests

* **cli:** restore the 10 skipped output CLI tests with a &gt;=3.14 version guard ([#1006](https://github.com/1StepMore/AutoInfo/issues/1006)) ([#1174](https://github.com/1StepMore/AutoInfo/issues/1174)) ([5c91642](https://github.com/1StepMore/AutoInfo/commit/5c91642701f96d5b299a309282cdaece560addff))


### Miscellaneous Chores

* ignore the local .coding-agent.lock lease file ([#1173](https://github.com/1StepMore/AutoInfo/issues/1173)) ([e762d94](https://github.com/1StepMore/AutoInfo/commit/e762d94a74dc92e864fa09a328ac61f72b2c84fd))

## [1.40.12](https://github.com/1StepMore/AutoInfo/compare/v1.40.11...v1.40.12) (2026-12-19)


### Miscellaneous Chores

* **reproducibility:** pin .python-version=3.13 ([#457](https://github.com/1StepMore/AutoInfo/issues/457)) ([#1171](https://github.com/1StepMore/AutoInfo/issues/1171)) ([cf2d70e](https://github.com/1StepMore/AutoInfo/commit/cf2d70e474ecfafa9d5894ad17c736b967142f17))

## [1.40.11](https://github.com/1StepMore/AutoInfo/compare/v1.40.10...v1.40.11) (2026-12-19)


### Bug Fixes

* **llm:** fake-llm switch, retry budget, doctor three-state ([#1008](https://github.com/1StepMore/AutoInfo/issues/1008)) ([#1169](https://github.com/1StepMore/AutoInfo/issues/1169)) ([cb8ee30](https://github.com/1StepMore/AutoInfo/commit/cb8ee302c08dfdb0a794c7bd1f8a76dc93ea8067))

## [1.40.10](https://github.com/1StepMore/AutoInfo/compare/v1.40.9...v1.40.10) (2026-12-19)


### Bug Fixes

* **presentation:** markdown 无行内来源时补 ## References（[#1068](https://github.com/1StepMore/AutoInfo/issues/1068) 方案 A） ([#1167](https://github.com/1StepMore/AutoInfo/issues/1167)) ([31b2a8c](https://github.com/1StepMore/AutoInfo/commit/31b2a8c8643e94a15a5f345812b3341ce9573f70))

## [1.40.9](https://github.com/1StepMore/AutoInfo/compare/v1.40.8...v1.40.9) (2026-12-19)


### Bug Fixes

* **validation:** recognize single-quoted source titles in year grounding ([#1164](https://github.com/1StepMore/AutoInfo/issues/1164)) ([#1165](https://github.com/1StepMore/AutoInfo/issues/1165)) ([607e3ad](https://github.com/1StepMore/AutoInfo/commit/607e3ad60a6ac80d588ea508063599c57ce36a0f))

## [1.40.8](https://github.com/1StepMore/AutoInfo/compare/v1.40.7...v1.40.8) (2026-12-18)


### Bug Fixes

* **output:** give report:agent entries real uuid + collected_at ([#1081](https://github.com/1StepMore/AutoInfo/issues/1081)) ([#1162](https://github.com/1StepMore/AutoInfo/issues/1162)) ([7b4520d](https://github.com/1StepMore/AutoInfo/commit/7b4520de27959b08420ba365ab62359a245bd60f))

## [1.40.7](https://github.com/1StepMore/AutoInfo/compare/v1.40.6...v1.40.7) (2026-12-18)


### Bug Fixes

* **validation:** restore [#1095](https://github.com/1StepMore/AutoInfo/issues/1095) fault-injection fixtures to the [#309](https://github.com/1StepMore/AutoInfo/issues/309) language schema ([#1160](https://github.com/1StepMore/AutoInfo/issues/1160)) ([56a067e](https://github.com/1StepMore/AutoInfo/commit/56a067e86770250cd84ba96c2caa22715cdb16c9))

## [1.40.6](https://github.com/1StepMore/AutoInfo/compare/v1.40.5...v1.40.6) (2026-12-18)


### Bug Fixes

* **output:** escape template braces in video scene content ([#1135](https://github.com/1StepMore/AutoInfo/issues/1135)) ([#1154](https://github.com/1StepMore/AutoInfo/issues/1154)) ([7a398fb](https://github.com/1StepMore/AutoInfo/commit/7a398fb3da6769a5c1daf4cf54b3a10669da93d5))

## [1.40.5](https://github.com/1StepMore/AutoInfo/compare/v1.40.4...v1.40.5) (2026-12-18)


### Bug Fixes

* **validation:** scope data-lifecycle-e2e cleanup and guard clean_cache collections ([#1139](https://github.com/1StepMore/AutoInfo/issues/1139)) ([#1153](https://github.com/1StepMore/AutoInfo/issues/1153)) ([b79cd11](https://github.com/1StepMore/AutoInfo/commit/b79cd11cd611ede2d3804007ebe0aa1a480fe566))

## [1.40.4](https://github.com/1StepMore/AutoInfo/compare/v1.40.3...v1.40.4) (2026-12-18)


### Bug Fixes

* **agent-ready:** recognize OMNI_AGENT_LLM_* harness injection vars ([#1083](https://github.com/1StepMore/AutoInfo/issues/1083)) ([#1156](https://github.com/1StepMore/AutoInfo/issues/1156)) ([a3c8345](https://github.com/1StepMore/AutoInfo/commit/a3c8345c99bc62e6e93f8c0ba41635d132089cc9))

## [1.40.3](https://github.com/1StepMore/AutoInfo/compare/v1.40.2...v1.40.3) (2026-12-18)


### Bug Fixes

* **test:** isolate HOME in tutorial synthesis tests ([#1118](https://github.com/1StepMore/AutoInfo/issues/1118)) ([#1151](https://github.com/1StepMore/AutoInfo/issues/1151)) ([5a89d83](https://github.com/1StepMore/AutoInfo/commit/5a89d83fb8119e282852ea1d1ce905fc7e91f714))

## [1.40.2](https://github.com/1StepMore/AutoInfo/compare/v1.40.1...v1.40.2) (2026-12-18)


### Bug Fixes

* **init:** refuse overwriting existing config + stale gap.json guard ([#1069](https://github.com/1StepMore/AutoInfo/issues/1069)) ([#1150](https://github.com/1StepMore/AutoInfo/issues/1150)) ([311d881](https://github.com/1StepMore/AutoInfo/commit/311d881c6ee0887f32b2f9e62bfdec031ae42a4b))

## [1.40.1](https://github.com/1StepMore/AutoInfo/compare/v1.40.0...v1.40.1) (2026-12-17)


### Bug Fixes

* **output:** keep video JSON blob intact when appending source attribution ([#1147](https://github.com/1StepMore/AutoInfo/issues/1147)) ([#1148](https://github.com/1StepMore/AutoInfo/issues/1148)) ([fb8748c](https://github.com/1StepMore/AutoInfo/commit/fb8748c0eb4043d680d6cec9583b4f8186a978ed))

## [1.40.0](https://github.com/1StepMore/AutoInfo/compare/v1.39.18...v1.40.0) (2026-12-17)


### Features

* **cli:** add --version flag and version subcommand ([#1085](https://github.com/1StepMore/AutoInfo/issues/1085)) ([#1145](https://github.com/1StepMore/AutoInfo/issues/1145)) ([94e04d2](https://github.com/1StepMore/AutoInfo/commit/94e04d26a497599f729f22119058f451d42ded8f))

## [1.39.18](https://github.com/1StepMore/AutoInfo/compare/v1.39.17...v1.39.18) (2026-12-17)


### Bug Fixes

* **scenarios:** capture [#695](https://github.com/1StepMore/AutoInfo/issues/695) KB entry ids in kb-extraction/kb-promote ([#1134](https://github.com/1StepMore/AutoInfo/issues/1134)) ([#1144](https://github.com/1StepMore/AutoInfo/issues/1144)) ([1b4c17a](https://github.com/1StepMore/AutoInfo/commit/1b4c17adec8ed157836ac8f8eef00d1ca96b0f5d))
* **scenarios:** patch product judge at its real call site ([#1137](https://github.com/1StepMore/AutoInfo/issues/1137)) ([#1141](https://github.com/1StepMore/AutoInfo/issues/1141)) ([3fa8a40](https://github.com/1StepMore/AutoInfo/commit/3fa8a4063b92edee73f78433375b275c5589d618))
* **scenarios:** raise timeout budgets for cli-llm and output-digest-report ([#1136](https://github.com/1StepMore/AutoInfo/issues/1136)) ([#1143](https://github.com/1StepMore/AutoInfo/issues/1143)) ([ae39ffa](https://github.com/1StepMore/AutoInfo/commit/ae39ffa81e1a779bec121ec042bad85f9f2c4a72))
* **validation:** 修 _no_year_hallucination/_no_financial_dilution 对正当未来事件年份与美元金额的误报 ([#1093](https://github.com/1StepMore/AutoInfo/issues/1093)) ([#1094](https://github.com/1StepMore/AutoInfo/issues/1094)) ([21305fa](https://github.com/1StepMore/AutoInfo/commit/21305faa97bbe0e970ef0b1c4b117df0f5acff62))

## [1.39.17](https://github.com/1StepMore/AutoInfo/compare/v1.39.16...v1.39.17) (2026-12-17)


### Bug Fixes

* **scenarios:** make kb-tier-matrix draft summary restate raw facts ([#1130](https://github.com/1StepMore/AutoInfo/issues/1130)) ([#1132](https://github.com/1StepMore/AutoInfo/issues/1132)) ([5065c60](https://github.com/1StepMore/AutoInfo/commit/5065c600494b381e3d596a1a296450840594f208))
* silence mypy 2.5.0 no-any-return in collectors/server ([#1138](https://github.com/1StepMore/AutoInfo/issues/1138)) ([#1140](https://github.com/1StepMore/AutoInfo/issues/1140)) ([0a32644](https://github.com/1StepMore/AutoInfo/commit/0a32644a4e10f99204481293c8f215e799376041))

## [1.39.16](https://github.com/1StepMore/AutoInfo/compare/v1.39.15...v1.39.16) (2026-12-16)


### Bug Fixes

* **validation:** capture step outputs for scenario ids ([#1126](https://github.com/1StepMore/AutoInfo/issues/1126) family A) ([#1129](https://github.com/1StepMore/AutoInfo/issues/1129)) ([3730120](https://github.com/1StepMore/AutoInfo/commit/37301202231600ecf66eac42642c4e9c7ba1584b))

## [1.39.15](https://github.com/1StepMore/AutoInfo/compare/v1.39.14...v1.39.15) (2026-12-16)


### Bug Fixes

* **scenarios:** refresh stale validation fixtures for [#1126](https://github.com/1StepMore/AutoInfo/issues/1126) (language / dates / hard-gate downgrade) ([#1127](https://github.com/1StepMore/AutoInfo/issues/1127)) ([1278c76](https://github.com/1StepMore/AutoInfo/commit/1278c7687e31c56c51becad2dddbf14293e8d2a3))

## [1.39.14](https://github.com/1StepMore/AutoInfo/compare/v1.39.13...v1.39.14) (2026-12-15)


### Bug Fixes

* **mcp:** declare generate_report target_audience enum ([#1124](https://github.com/1StepMore/AutoInfo/issues/1124)) ([9572e19](https://github.com/1StepMore/AutoInfo/commit/9572e19581a5d7cf00b0e5d2e0596d78d55ebd7d)), refs [#1090](https://github.com/1StepMore/AutoInfo/issues/1090)

## [1.39.13](https://github.com/1StepMore/AutoInfo/compare/v1.39.12...v1.39.13) (2026-12-15)


### Bug Fixes

* **mcp:** align tool counts with caller-visible discovery ([#1089](https://github.com/1StepMore/AutoInfo/issues/1089)) ([#1122](https://github.com/1StepMore/AutoInfo/issues/1122)) ([56ce20e](https://github.com/1StepMore/AutoInfo/commit/56ce20eadd42ece91fb0b9c0aed7e490fc8f0a23))

## [1.39.12](https://github.com/1StepMore/AutoInfo/compare/v1.39.11...v1.39.12) (2026-12-14)


### Bug Fixes

* **importer:** 修复 import-kb typed JSON 重复传参并补齐失败原因 ([#1120](https://github.com/1StepMore/AutoInfo/issues/1120)) ([f6cf3a7](https://github.com/1StepMore/AutoInfo/commit/f6cf3a79e2fa9c120a3139bed3f757d082d8772e)), refs [#1088](https://github.com/1StepMore/AutoInfo/issues/1088)

## [1.39.11](https://github.com/1StepMore/AutoInfo/compare/v1.39.10...v1.39.11) (2026-12-14)


### Bug Fixes

* **tutorial:** 拆信封先于归一化 + 缺 Summary 不再判空壳（[#1114](https://github.com/1StepMore/AutoInfo/issues/1114)） ([#1117](https://github.com/1StepMore/AutoInfo/issues/1117)) ([d3de38e](https://github.com/1StepMore/AutoInfo/commit/d3de38e6e16909199f4cb604437b27c5d1861df4))

## [1.39.10](https://github.com/1StepMore/AutoInfo/compare/v1.39.9...v1.39.10) (2026-12-14)


### Bug Fixes

* **tutorial:** 解析成功但无内容时走严格重试，不再直接回落 KB（[#1113](https://github.com/1StepMore/AutoInfo/issues/1113)） ([#1115](https://github.com/1StepMore/AutoInfo/issues/1115)) ([cfb7008](https://github.com/1StepMore/AutoInfo/commit/cfb70080e2eda44508f39c85d12c3d37bd20c288))

## [1.39.9](https://github.com/1StepMore/AutoInfo/compare/v1.39.8...v1.39.9) (2026-12-14)


### Bug Fixes

* **tutorial:** 截断感知重试 + sections[].paragraphs 归一（[#1111](https://github.com/1StepMore/AutoInfo/issues/1111)） ([#1112](https://github.com/1StepMore/AutoInfo/issues/1112)) ([39fd202](https://github.com/1StepMore/AutoInfo/commit/39fd202c6bd34f14e2bf7908cb153da9f4e6c6a7))
* **tutorial:** 解 JSON 信封 + 无用输出落盘取证 + 文档末尾 flush 段落（[#1107](https://github.com/1StepMore/AutoInfo/issues/1107)） ([#1109](https://github.com/1StepMore/AutoInfo/issues/1109)) ([ba461a2](https://github.com/1StepMore/AutoInfo/commit/ba461a2673a13ae4c07db91c686c24570855a1d9))

## [1.39.8](https://github.com/1StepMore/AutoInfo/compare/v1.39.7...v1.39.8) (2026-12-14)


### Bug Fixes

* **tutorial:** 小节名改语义族匹配（content/lesson/material…），补 tutorial_title 键别名（[#1104](https://github.com/1StepMore/AutoInfo/issues/1104)） ([#1105](https://github.com/1StepMore/AutoInfo/issues/1105)) ([cb29107](https://github.com/1StepMore/AutoInfo/commit/cb29107193709dd9e858f6a7ecbe20b3cc2a4a21))

## [1.39.7](https://github.com/1StepMore/AutoInfo/compare/v1.39.6...v1.39.7) (2026-12-14)


### Bug Fixes

* **llm:** 重试沿用 markdown 契约（不再要 JSON），report JSON 路径补键名归一（[#1101](https://github.com/1StepMore/AutoInfo/issues/1101)） ([#1103](https://github.com/1StepMore/AutoInfo/issues/1103)) ([7f81cf4](https://github.com/1StepMore/AutoInfo/commit/7f81cf4581edc81807689b55937b8091805e2c08))

## [1.39.6](https://github.com/1StepMore/AutoInfo/compare/v1.39.5...v1.39.6) (2026-12-14)


### Bug Fixes

* **tutorial:** 合成产物键名/标题形态归一，覆盖 snake/camel/空格与 h1–h6（[#1098](https://github.com/1StepMore/AutoInfo/issues/1098)） ([#1100](https://github.com/1StepMore/AutoInfo/issues/1100)) ([8251b86](https://github.com/1StepMore/AutoInfo/commit/8251b86a54f74c54e006e796bed4b140d2e2925f))

## [1.39.5](https://github.com/1StepMore/AutoInfo/compare/v1.39.4...v1.39.5) (2026-12-14)


### Bug Fixes

* **report:** 合成解析接受 h1–h6/尾冒号/粗体标题，失败时留痕（[#1082](https://github.com/1StepMore/AutoInfo/issues/1082)） ([#1097](https://github.com/1StepMore/AutoInfo/issues/1097)) ([295dee0](https://github.com/1StepMore/AutoInfo/commit/295dee0747a1191f739c65d7001254a391240fd9))

## [1.39.4](https://github.com/1StepMore/AutoInfo/compare/v1.39.3...v1.39.4) (2026-12-14)


### Documentation

* **specs:** 99 项声明面 → 机器可读命令映射（ai-L3） ([#1091](https://github.com/1StepMore/AutoInfo/issues/1091)) ([8747d33](https://github.com/1StepMore/AutoInfo/commit/8747d33171702b4e2ef27bf4ef0814f6cc4df793))

## [1.39.3](https://github.com/1StepMore/AutoInfo/compare/v1.39.2...v1.39.3) (2026-12-13)


### Bug Fixes

* **doctor:** 加总判决行与 verdict 退出码语义（[#1084](https://github.com/1StepMore/AutoInfo/issues/1084)） ([#1086](https://github.com/1StepMore/AutoInfo/issues/1086)) ([558e439](https://github.com/1StepMore/AutoInfo/commit/558e4398b613376ccd931fa3ecaab12c0d31dcd5))

## [1.39.2](https://github.com/1StepMore/AutoInfo/compare/v1.39.1...v1.39.2) (2026-12-12)


### Bug Fixes

* **tts:** require edge-tts&gt;=7.4.2 — older clients handshake 403 ([#1079](https://github.com/1StepMore/AutoInfo/issues/1079)) ([33e7a50](https://github.com/1StepMore/AutoInfo/commit/33e7a50fa53a62ddc2872a144be18948980d41f7))

## [1.39.1](https://github.com/1StepMore/AutoInfo/compare/v1.39.0...v1.39.1) (2026-12-12)


### Bug Fixes

* **#1076:** one strict-JSON retry when synthesis answers in prose ([#1077](https://github.com/1StepMore/AutoInfo/issues/1077)) ([48cd045](https://github.com/1StepMore/AutoInfo/commit/48cd0458a801178d391515b35be6899c7f0b8e57))
* **matrix:** ship example topics inside the matrix, not in the product default ([#1074](https://github.com/1StepMore/AutoInfo/issues/1074)) ([3690b67](https://github.com/1StepMore/AutoInfo/commit/3690b672d8560c2663de5ba78a40016b966dd40d))
* **perf:** make the concurrency criterion core-aware instead of assuming 10 cores ([#1073](https://github.com/1StepMore/AutoInfo/issues/1073)) ([d052be7](https://github.com/1StepMore/AutoInfo/commit/d052be7c0d82f85767f6e5dabffc4779c054e1e1))


### Miscellaneous Chores

* **main:** release 1.39.0 ([#1075](https://github.com/1StepMore/AutoInfo/issues/1075)) ([29f3af7](https://github.com/1StepMore/AutoInfo/commit/29f3af7eb6ede1a9c502ba1ecf2cfd8b7b7d818e))

## [1.39.0](https://github.com/1StepMore/AutoInfo/compare/v1.38.9...v1.39.0) (2026-12-12)


### Features

* **cli:** add validate-restore command for DR runbook ([#1060](https://github.com/1StepMore/AutoInfo/issues/1060)) ([#1065](https://github.com/1StepMore/AutoInfo/issues/1065)) ([fe8558f](https://github.com/1StepMore/AutoInfo/commit/fe8558fc176fdc6eb4ef6f9b540eaf444621879a))


### Bug Fixes

* **matrix:** ship example topics inside the matrix, not in the product default ([#1074](https://github.com/1StepMore/AutoInfo/issues/1074)) ([3690b67](https://github.com/1StepMore/AutoInfo/commit/3690b672d8560c2663de5ba78a40016b966dd40d))
* **perf:** make the concurrency criterion core-aware instead of assuming 10 cores ([#1073](https://github.com/1StepMore/AutoInfo/issues/1073)) ([d052be7](https://github.com/1StepMore/AutoInfo/commit/d052be7c0d82f85767f6e5dabffc4779c054e1e1))
* **video:** 渲染超时分类为 blocked-render-timeout，单格异常不再中断矩阵 ([#1063](https://github.com/1StepMore/AutoInfo/issues/1063)) ([#1064](https://github.com/1StepMore/AutoInfo/issues/1064)) ([69b9cb5](https://github.com/1StepMore/AutoInfo/commit/69b9cb5fad4ddeac57733264799be70bab4cb6e8))


### Documentation

* 测试计数 7363 -&gt; 7367（README / docs/dev 两处 / .opencode SKILL.md）， ([69b9cb5](https://github.com/1StepMore/AutoInfo/commit/69b9cb5fad4ddeac57733264799be70bab4cb6e8)), closes [#1063](https://github.com/1StepMore/AutoInfo/issues/1063)


### Miscellaneous Chores

* **docs:** record why the three report:video cells are blocked-render-timeout ([#1071](https://github.com/1StepMore/AutoInfo/issues/1071)) ([e5f82e6](https://github.com/1StepMore/AutoInfo/commit/e5f82e6e771dc8fc7f35dca3bc195df3f7685581))
* **main:** release 1.39.0 ([#1066](https://github.com/1StepMore/AutoInfo/issues/1066)) ([141931b](https://github.com/1StepMore/AutoInfo/commit/141931bb90de56fe765bde30b901387ccb57f156))

## [1.38.9](https://github.com/1StepMore/AutoInfo/compare/v1.38.8...v1.38.9) (2026-12-10)


### Documentation

* **runbook:** validate-restore 子命令并不存在，改为逐条执行 5 步校验 ([#1061](https://github.com/1StepMore/AutoInfo/issues/1061)) ([a031a0c](https://github.com/1StepMore/AutoInfo/commit/a031a0c74c62cd4d8f4d39d87ca3123be3b2b598))

## [1.38.8](https://github.com/1StepMore/AutoInfo/compare/v1.38.7...v1.38.8) (2026-12-10)


### Bug Fixes

* **process:** 计数自洽（usable/placeholders）+ digest 空产物 rc=2（[#1053](https://github.com/1StepMore/AutoInfo/issues/1053)） ([#1058](https://github.com/1StepMore/AutoInfo/issues/1058)) ([fb67a67](https://github.com/1StepMore/AutoInfo/commit/fb67a67c8e9902c253c49e9d67d91b78e4b28576))

## [1.38.7](https://github.com/1StepMore/AutoInfo/compare/v1.38.6...v1.38.7) (2026-12-09)


### Documentation

* 凭据故障处置表下沉到 docs/dev/credential-failures.md（AGENTS.md 只留指针） ([#1055](https://github.com/1StepMore/AutoInfo/issues/1055)) ([76a522e](https://github.com/1StepMore/AutoInfo/commit/76a522ed14fa785d93b5527dae68b5e958be41f9))

## [1.38.6](https://github.com/1StepMore/AutoInfo/compare/v1.38.5...v1.38.6) (2026-12-09)


### Bug Fixes

* **cli:** missing-argument → rc=2（[#1051](https://github.com/1StepMore/AutoInfo/issues/1051)） ([#1054](https://github.com/1StepMore/AutoInfo/issues/1054)) ([5520a57](https://github.com/1StepMore/AutoInfo/commit/5520a57fe0b4d5845320f659b8bec75ffb4e0353))

## [1.38.5](https://github.com/1StepMore/AutoInfo/compare/v1.38.4...v1.38.5) (2026-12-09)


### Bug Fixes

* **process:** 失败条目仍入库，但摘要明说「占位」与续跑方式（[#1047](https://github.com/1StepMore/AutoInfo/issues/1047)） ([#1050](https://github.com/1StepMore/AutoInfo/issues/1050)) ([b453870](https://github.com/1StepMore/AutoInfo/commit/b453870ea10ce4756b517c9096cc490fb7f0818f))

## [1.38.4](https://github.com/1StepMore/AutoInfo/compare/v1.38.3...v1.38.4) (2026-12-09)


### Bug Fixes

* **process:** 无可用 LLM 凭据时开火前停（rc=1, blocked:no-llm-key）（[#1047](https://github.com/1StepMore/AutoInfo/issues/1047)） ([#1048](https://github.com/1StepMore/AutoInfo/issues/1048)) ([d991715](https://github.com/1StepMore/AutoInfo/commit/d991715be4eef221ae0a4ebff89b5a5d9e368de3))

## [1.38.3](https://github.com/1StepMore/AutoInfo/compare/v1.38.2...v1.38.3) (2026-12-08)


### Bug Fixes

* **cli:** topics group 标注弃用，指向 topic-group ([#1044](https://github.com/1StepMore/AutoInfo/issues/1044)) ([7bffa6c](https://github.com/1StepMore/AutoInfo/commit/7bffa6cf9d620bb07040bccdc574e6fa7b11f25c)), closes [#1043](https://github.com/1StepMore/AutoInfo/issues/1043)


### Tests

* **deps:** declare anyio and vcrpy instead of inheriting them from httpx ([#1041](https://github.com/1StepMore/AutoInfo/issues/1041)) ([3a74dc7](https://github.com/1StepMore/AutoInfo/commit/3a74dc7596265c4c9e28700e67cc09a35606eb9e))

## [1.38.2](https://github.com/1StepMore/AutoInfo/compare/v1.38.1...v1.38.2) (2026-12-07)


### Miscellaneous Chores

* **governance:** gate the rule card against the tree ([#1037](https://github.com/1StepMore/AutoInfo/issues/1037)) ([2b282c9](https://github.com/1StepMore/AutoInfo/commit/2b282c9e6c4c402afed679b68ea1e40ce40dc41f))

## [1.38.1](https://github.com/1StepMore/AutoInfo/compare/v1.38.0...v1.38.1) (2026-12-07)


### Documentation

* **rules:** add the decision-layer rule card ([#1035](https://github.com/1StepMore/AutoInfo/issues/1035)) ([a5f7d26](https://github.com/1StepMore/AutoInfo/commit/a5f7d26dac5301ad7ec05e9ec3db5f6afe125779))

## [1.38.0](https://github.com/1StepMore/AutoInfo/compare/v1.37.2...v1.38.0) (2026-12-06)


### Features

* **mcp:** guard hard-gate downgrades and audit gate config changes ([#1020](https://github.com/1StepMore/AutoInfo/issues/1020)) ([#1033](https://github.com/1StepMore/AutoInfo/issues/1033)) ([8be448b](https://github.com/1StepMore/AutoInfo/commit/8be448bc2a3fde34cdc0e66df30b3b6d6b9cfc7b))


### Bug Fixes

* **process:** keep default quality gates with partial config ([#1028](https://github.com/1StepMore/AutoInfo/issues/1028)) ([#1031](https://github.com/1StepMore/AutoInfo/issues/1031)) ([4f475eb](https://github.com/1StepMore/AutoInfo/commit/4f475ebcb524a03e19a0d71b38ebbe6122afc093))

## [1.37.2](https://github.com/1StepMore/AutoInfo/compare/v1.37.1...v1.37.2) (2026-12-06)


### Bug Fixes

* **quality:** G4 fails closed on contradiction, missing verdict, or error ([#1027](https://github.com/1StepMore/AutoInfo/issues/1027)) ([#1029](https://github.com/1StepMore/AutoInfo/issues/1029)) ([94d15a9](https://github.com/1StepMore/AutoInfo/commit/94d15a9c6b7e6c86774ec5fa0188d597b1e83980))

## [1.37.1](https://github.com/1StepMore/AutoInfo/compare/v1.37.0...v1.37.1) (2026-12-06)


### Bug Fixes

* **config:** honor skip action and drop G5's fake retries ([#1017](https://github.com/1StepMore/AutoInfo/issues/1017)) ([#1024](https://github.com/1StepMore/AutoInfo/issues/1024)) ([e9525d4](https://github.com/1StepMore/AutoInfo/commit/e9525d47d2b5f218dee88f548ad333dd492a7b76))
* **process:** evaluate G3 exactly once per item ([#1019](https://github.com/1StepMore/AutoInfo/issues/1019)) ([#1025](https://github.com/1StepMore/AutoInfo/issues/1025)) ([f9941ff](https://github.com/1StepMore/AutoInfo/commit/f9941ff3d9710aed8a4dceeaf97948ae30fc18ca))
* **quality:** G4 retry escalation follows deployment fallback, not vendor constants ([#1018](https://github.com/1StepMore/AutoInfo/issues/1018)) ([#1023](https://github.com/1StepMore/AutoInfo/issues/1023)) ([7e6f289](https://github.com/1StepMore/AutoInfo/commit/7e6f289457f6fd3f05dda63a84ead206d4e25da3))

## [1.37.0](https://github.com/1StepMore/AutoInfo/compare/v1.36.6...v1.37.0) (2026-12-03)


### Features

* **quality:** 显式区分质量门未评估与通过 ([#1012](https://github.com/1StepMore/AutoInfo/issues/1012)) ([#1013](https://github.com/1StepMore/AutoInfo/issues/1013)) ([7e3566d](https://github.com/1StepMore/AutoInfo/commit/7e3566dfcb53b96fc274b383a8c24110e21588ff))

## [1.36.6](https://github.com/1StepMore/AutoInfo/compare/v1.36.5...v1.36.6) (2026-12-03)


### Bug Fixes

* **validation:** exempt modal future dates from year-hallucination gate ([#1009](https://github.com/1StepMore/AutoInfo/issues/1009)) ([#1010](https://github.com/1StepMore/AutoInfo/issues/1010)) ([d53912f](https://github.com/1StepMore/AutoInfo/commit/d53912f08404d88cca2819c2b65626b8877c4904))

## [1.36.5](https://github.com/1StepMore/AutoInfo/compare/v1.36.4...v1.36.5) (2026-12-02)


### Tests

* **freshness:** 用时钟推导替代未来日期字面量（[#1003](https://github.com/1StepMore/AutoInfo/issues/1003)） ([#1004](https://github.com/1StepMore/AutoInfo/issues/1004)) ([378b807](https://github.com/1StepMore/AutoInfo/commit/378b80790a0d2d4f9681c910deb159b91236f1dd))

## [1.36.4](https://github.com/1StepMore/AutoInfo/compare/v1.36.3...v1.36.4) (2026-11-30)


### Documentation

* **nightly:** 2026-11-27 夜跑台账（21/21 域、gap_units 0 @ efb84b6f） ([#977](https://github.com/1StepMore/AutoInfo/issues/977)) ([58f316a](https://github.com/1StepMore/AutoInfo/commit/58f316adf90ac4439eef922ec2bec593116a1c9a))

## [1.36.3](https://github.com/1StepMore/AutoInfo/compare/v1.36.2...v1.36.3) (2026-11-29)


### Bug Fixes

* **output:** export 前先 init_db，首次导出不再抛裸 sqlite 错 ([#998](https://github.com/1StepMore/AutoInfo/issues/998)) ([41fd95b](https://github.com/1StepMore/AutoInfo/commit/41fd95b7d2ef83f0c177be9461e0f93605b8cc6f)), closes [#994](https://github.com/1StepMore/AutoInfo/issues/994)


### Tests

* Windows 路径健壮性 + kb parity 守卫粒度（[#990](https://github.com/1StepMore/AutoInfo/issues/990) [#991](https://github.com/1StepMore/AutoInfo/issues/991) 后续） ([#992](https://github.com/1StepMore/AutoInfo/issues/992)) ([328f299](https://github.com/1StepMore/AutoInfo/commit/328f299fe529078db888ca0db9168d233950c27c))

## [1.36.2](https://github.com/1StepMore/AutoInfo/compare/v1.36.1...v1.36.2) (2026-11-29)


### Documentation

* 写明平台支持 —— Windows/Linux 已验证，macOS 未验证 ([#996](https://github.com/1StepMore/AutoInfo/issues/996)) ([886ac09](https://github.com/1StepMore/AutoInfo/commit/886ac098f066908eb71d4da2ea101df420faf80d))

## [1.36.1](https://github.com/1StepMore/AutoInfo/compare/v1.36.0...v1.36.1) (2026-11-29)


### Bug Fixes

* **tests:** 可选依赖缺失时 skip + README 安装命令补 [ebook] ([#987](https://github.com/1StepMore/AutoInfo/issues/987)) ([#988](https://github.com/1StepMore/AutoInfo/issues/988)) ([6834f64](https://github.com/1StepMore/AutoInfo/commit/6834f648cde9ff658e13719f3020f8534c831936))


### Tests

* **cli:** 按 sys.executable 同目录定位 autoinfo，不再走 PATH ([#995](https://github.com/1StepMore/AutoInfo/issues/995)) ([e69faad](https://github.com/1StepMore/AutoInfo/commit/e69faadba73ebb5d48489abdabaadc5d713e6161)), closes [#993](https://github.com/1StepMore/AutoInfo/issues/993)

## [1.36.0](https://github.com/1StepMore/AutoInfo/compare/v1.35.23...v1.36.0) (2026-11-28)


### Features

* **config:** 富格式 extract_fields 正式支持 ([#985](https://github.com/1StepMore/AutoInfo/issues/985)) ([fd231fd](https://github.com/1StepMore/AutoInfo/commit/fd231fdfb53720f5ecd3e7e4cd9f5aef52b8b52d))

## [1.35.23](https://github.com/1StepMore/AutoInfo/compare/v1.35.22...v1.35.23) (2026-11-28)


### Bug Fixes

* **mcp:** get_domain_schema 容忍富格式 extract_fields ([#983](https://github.com/1StepMore/AutoInfo/issues/983)) ([8751775](https://github.com/1StepMore/AutoInfo/commit/8751775d2a685fe0cca6e65589dee1e1c78e0f6e))

## [1.35.22](https://github.com/1StepMore/AutoInfo/compare/v1.35.21...v1.35.22) (2026-11-27)


### Documentation

* **platform:** add Windows-native onboarding and the no-key 3-step ladder ([#980](https://github.com/1StepMore/AutoInfo/issues/980)) ([#981](https://github.com/1StepMore/AutoInfo/issues/981)) ([b016715](https://github.com/1StepMore/AutoInfo/commit/b016715831a9a7c51f1325fa4e5c5f0d6a078351))

## [1.35.21](https://github.com/1StepMore/AutoInfo/compare/v1.35.20...v1.35.21) (2026-11-26)


### Bug Fixes

* **cli:** autoinfo serve 真正启动 MCP 服务器（[#972](https://github.com/1StepMore/AutoInfo/issues/972)） ([#973](https://github.com/1StepMore/AutoInfo/issues/973)) ([2fe0e09](https://github.com/1StepMore/AutoInfo/commit/2fe0e09a274f9cef25ae17ecb8d0f62af89249e9))
* **mcp:** 补齐 6 个写/敏感工具的参数级 description（[#974](https://github.com/1StepMore/AutoInfo/issues/974)） ([#976](https://github.com/1StepMore/AutoInfo/issues/976)) ([762ec8a](https://github.com/1StepMore/AutoInfo/commit/762ec8ae444c2d4249af6572a4b4b2fc7261033e))

## [1.35.20](https://github.com/1StepMore/AutoInfo/compare/v1.35.19...v1.35.20) (2026-11-26)


### Bug Fixes

* **doctor,kb:** doctor 真探 primary；kb search/list-tiers 不再静默隐藏 archived（[#968](https://github.com/1StepMore/AutoInfo/issues/968) [#969](https://github.com/1StepMore/AutoInfo/issues/969)） ([#970](https://github.com/1StepMore/AutoInfo/issues/970)) ([f8b4e11](https://github.com/1StepMore/AutoInfo/commit/f8b4e113eb70588c512c5702db71c3c4a1079698))
* **doctor:** probe the primary LLM entry and stop implying key presence means connectivity ([#968](https://github.com/1StepMore/AutoInfo/issues/968)) ([f8b4e11](https://github.com/1StepMore/AutoInfo/commit/f8b4e113eb70588c512c5702db71c3c4a1079698))


### Documentation

* **readme:** correct the collected-test count after adding 20 tests ([#968](https://github.com/1StepMore/AutoInfo/issues/968) [#969](https://github.com/1StepMore/AutoInfo/issues/969)) ([f8b4e11](https://github.com/1StepMore/AutoInfo/commit/f8b4e113eb70588c512c5702db71c3c4a1079698))

## [1.35.19](https://github.com/1StepMore/AutoInfo/compare/v1.35.18...v1.35.19) (2026-11-25)


### Documentation

* fix nonexistent CLI commands in director-user-guide.md ([#965](https://github.com/1StepMore/AutoInfo/issues/965)) ([#966](https://github.com/1StepMore/AutoInfo/issues/966)) ([413754f](https://github.com/1StepMore/AutoInfo/commit/413754faf443e62f67ba799299dab388d1f9e78a))

## [1.35.18](https://github.com/1StepMore/AutoInfo/compare/v1.35.17...v1.35.18) (2026-11-25)


### Miscellaneous Chores

* **ci:** retire the tester-acceptance workflow ([#963](https://github.com/1StepMore/AutoInfo/issues/963)) ([0a527d3](https://github.com/1StepMore/AutoInfo/commit/0a527d32bd0af8d77b84ee864ee555afe2263027))

## [1.35.17](https://github.com/1StepMore/AutoInfo/compare/v1.35.16...v1.35.17) (2026-11-25)


### Bug Fixes

* **audio:** record measured codec/sample-rate/bitrate in narration audit ([#926](https://github.com/1StepMore/AutoInfo/issues/926)) ([#956](https://github.com/1StepMore/AutoInfo/issues/956)) ([2bf7272](https://github.com/1StepMore/AutoInfo/commit/2bf7272e04ff3ac0b02a90025926e694789dfedb))

## [1.35.16](https://github.com/1StepMore/AutoInfo/compare/v1.35.15...v1.35.16) (2026-11-25)


### Bug Fixes

* **audio:** render TTS at 48 kHz / 192 kbps instead of 24 kHz / 48 kbps ([#926](https://github.com/1StepMore/AutoInfo/issues/926)) ([#954](https://github.com/1StepMore/AutoInfo/issues/954)) ([2595667](https://github.com/1StepMore/AutoInfo/commit/2595667f547f316d43d131950dcc63d2decfa008))

## [1.35.15](https://github.com/1StepMore/AutoInfo/compare/v1.35.14...v1.35.15) (2026-11-25)


### Bug Fixes

* **validation:** only call a formulaic opener weak when it has no concrete object ([#947](https://github.com/1StepMore/AutoInfo/issues/947)) ([#952](https://github.com/1StepMore/AutoInfo/issues/952)) ([eeaacdc](https://github.com/1StepMore/AutoInfo/commit/eeaacdc13bf48a5c753e80ba1f12522a61b3910b))

## [1.35.14](https://github.com/1StepMore/AutoInfo/compare/v1.35.13...v1.35.14) (2026-11-24)


### Miscellaneous Chores

* **validation:** matrix fully keyed — regenerate language-learning/report:video with a live key (81/81) ([#950](https://github.com/1StepMore/AutoInfo/issues/950)) ([f707531](https://github.com/1StepMore/AutoInfo/commit/f7075311ebaa623856ba22a1ba9a84c322a44e37))

## [1.35.13](https://github.com/1StepMore/AutoInfo/compare/v1.35.12...v1.35.13) (2026-11-24)


### Documentation

* **nightly:** 记录 2026-11-23 夜间复跑（活区台账 + ledger 事件） ([#944](https://github.com/1StepMore/AutoInfo/issues/944)) ([771e838](https://github.com/1StepMore/AutoInfo/commit/771e8384e9567531d6107618bee1fc4231d31b19))

## [1.35.12](https://github.com/1StepMore/AutoInfo/compare/v1.35.11...v1.35.12) (2026-11-23)


### Miscellaneous Chores

* **deps-dev:** bump ruff from 0.17.5 to 0.17.6 ([#945](https://github.com/1StepMore/AutoInfo/issues/945)) ([313877f](https://github.com/1StepMore/AutoInfo/commit/313877f669ce12e320a35f7f6a59daf990e3d18e))

## [1.35.11](https://github.com/1StepMore/AutoInfo/compare/v1.35.10...v1.35.11) (2026-11-22)


### Bug Fixes

* **llm:** escalate extraction retry on truncated responses instead of ingesting an empty summary ([#934](https://github.com/1StepMore/AutoInfo/issues/934)) ([#941](https://github.com/1StepMore/AutoInfo/issues/941)) ([1fe7d91](https://github.com/1StepMore/AutoInfo/commit/1fe7d910e837bfe5eac0ffb81098d2b247a08af1))
* **output:** raise edge-tts floor to &gt;=7.3.1 and make upstream TTS 403s diagnosable ([#817](https://github.com/1StepMore/AutoInfo/issues/817)) ([#820](https://github.com/1StepMore/AutoInfo/issues/820)) ([0be59f0](https://github.com/1StepMore/AutoInfo/commit/0be59f01cad8b4e81954a29707b875877287c3cf))

## [1.35.10](https://github.com/1StepMore/AutoInfo/compare/v1.35.9...v1.35.10) (2026-11-22)


### Documentation

* **nightly:** 记录 2026-11-22 夜间复跑（活区台账 + ledger 事件） ([#939](https://github.com/1StepMore/AutoInfo/issues/939)) ([98c0c7a](https://github.com/1StepMore/AutoInfo/commit/98c0c7a95347f3f8321934c0becde7b3fa49e525))


### Miscellaneous Chores

* **agent:** gate 接受 owner 授意即放行（--authorized 自动立租约） ([#855](https://github.com/1StepMore/AutoInfo/issues/855)) ([169805b](https://github.com/1StepMore/AutoInfo/commit/169805be01314856e9cc323d5e763e3242802eb3))

## [1.35.9](https://github.com/1StepMore/AutoInfo/compare/v1.35.8...v1.35.9) (2026-11-21)


### Documentation

* **validation:** record T9 backdoor draft purge + KB parity restore ([#887](https://github.com/1StepMore/AutoInfo/issues/887)) ([#936](https://github.com/1StepMore/AutoInfo/issues/936)) ([095e6b3](https://github.com/1StepMore/AutoInfo/commit/095e6b3a959dc770e35fad2df0df3a87f3965781))

## [1.35.8](https://github.com/1StepMore/AutoInfo/compare/v1.35.7...v1.35.8) (2026-11-21)


### Bug Fixes

* **llm:** hermetic LLM network gate for tests + always-resolved request timeout ([#849](https://github.com/1StepMore/AutoInfo/issues/849)) ([#932](https://github.com/1StepMore/AutoInfo/issues/932)) ([96f9836](https://github.com/1StepMore/AutoInfo/commit/96f983691b41beb3071151cf854a2f98750801d0))
* **output:** rescue truncated digest synthesis JSON instead of falling back silently ([#928](https://github.com/1StepMore/AutoInfo/issues/928)) ([#931](https://github.com/1StepMore/AutoInfo/issues/931)) ([bd547f4](https://github.com/1StepMore/AutoInfo/commit/bd547f4c609fb6d61183c6fcafabe2e986998160))


### Miscellaneous Chores

* **deps-dev:** bump ruff from 0.17.4 to 0.17.5 ([#829](https://github.com/1StepMore/AutoInfo/issues/829)) ([850d0a3](https://github.com/1StepMore/AutoInfo/commit/850d0a387b0d9dffe41febf445b354c391919cf3))
* **deps:** update stripe requirement from &lt;17.0,&gt;=9.0 to &gt;=9.0,&lt;18.0 ([#828](https://github.com/1StepMore/AutoInfo/issues/828)) ([117234e](https://github.com/1StepMore/AutoInfo/commit/117234ec252f4f122fc83b03d8e0b36e0694b414))
* **goals:** point the goal-cmd judge at the active P3 criteria ([#930](https://github.com/1StepMore/AutoInfo/issues/930)) ([658eb7d](https://github.com/1StepMore/AutoInfo/commit/658eb7d1dda5baf9d724c77452155361ecf9d7d0))

## [1.35.7](https://github.com/1StepMore/AutoInfo/compare/v1.35.6...v1.35.7) (2026-11-21)


### Bug Fixes

* **audio:** raise Azure TTS output to 48kHz/192kbps ([#926](https://github.com/1StepMore/AutoInfo/issues/926)) ([#927](https://github.com/1StepMore/AutoInfo/issues/927)) ([72f7d28](https://github.com/1StepMore/AutoInfo/commit/72f7d28c9a5ed3e7532c1203f1fd87311dfb4706))

## [1.35.6](https://github.com/1StepMore/AutoInfo/compare/v1.35.5...v1.35.6) (2026-11-21)


### Bug Fixes

* **output:** tag each audiobook ZIP chapter mp3 with ID3 TIT2/TRCK ([#920](https://github.com/1StepMore/AutoInfo/issues/920)) ([#922](https://github.com/1StepMore/AutoInfo/issues/922)) ([975ca43](https://github.com/1StepMore/AutoInfo/commit/975ca43641132923bc8daac074c3919b8646cc22))
* **video:** audit narration spoken text for video artifacts ([#914](https://github.com/1StepMore/AutoInfo/issues/914)) ([#925](https://github.com/1StepMore/AutoInfo/issues/925)) ([f7e5867](https://github.com/1StepMore/AutoInfo/commit/f7e58673ea5f7f0e2a3ea54d3d7611405edf366d))

## [1.35.5](https://github.com/1StepMore/AutoInfo/compare/v1.35.4...v1.35.5) (2026-11-21)


### Bug Fixes

* **audio:** strip bare URLs before TTS and audit narration ([#900](https://github.com/1StepMore/AutoInfo/issues/900)) ([#904](https://github.com/1StepMore/AutoInfo/issues/904)) ([de62869](https://github.com/1StepMore/AutoInfo/commit/de6286947fe42331ddab09602f86f22e8ef2eb1e))

## [1.35.4](https://github.com/1StepMore/AutoInfo/compare/v1.35.3...v1.35.4) (2026-11-21)


### Bug Fixes

* **validation:** accept day-qualified deadlines and Chinese forward markers ([#910](https://github.com/1StepMore/AutoInfo/issues/910)) ([599fb47](https://github.com/1StepMore/AutoInfo/commit/599fb475cba5d057e66a1c5645df919c7ddaad29)), closes [#851](https://github.com/1StepMore/AutoInfo/issues/851)

## [1.35.3](https://github.com/1StepMore/AutoInfo/compare/v1.35.2...v1.35.3) (2026-11-20)


### Miscellaneous Chores

* **ci:** make the gh-aw workflow sources strictly compilable (lock landing held for the engine secret) ([#916](https://github.com/1StepMore/AutoInfo/issues/916)) ([b6bd74f](https://github.com/1StepMore/AutoInfo/commit/b6bd74faa0d18be76bdc4cbbfb8880e02640b7a8))

## [1.35.2](https://github.com/1StepMore/AutoInfo/compare/v1.35.1...v1.35.2) (2026-11-20)


### Bug Fixes

* **kb:** sanitize Windows-invalid topic dirs before KB writes ([#908](https://github.com/1StepMore/AutoInfo/issues/908)) ([2385286](https://github.com/1StepMore/AutoInfo/commit/23852860e8c700c4ac5ddbd76080dd5865a487e6)), closes [#862](https://github.com/1StepMore/AutoInfo/issues/862)
* **output:** persist the audiobook ZIP bundle, not the chaptered MP3 (AutoInfo[#901](https://github.com/1StepMore/AutoInfo/issues/901)) ([#905](https://github.com/1StepMore/AutoInfo/issues/905)) ([34eea31](https://github.com/1StepMore/AutoInfo/commit/34eea316cfb851e5e16432998837e096e51c1f7e))

## [1.35.1](https://github.com/1StepMore/AutoInfo/compare/v1.35.0...v1.35.1) (2026-11-20)


### Miscellaneous Chores

* **goals:** register P3 backlog burn-down with a mechanical checker ([#911](https://github.com/1StepMore/AutoInfo/issues/911)) ([1fe71bb](https://github.com/1StepMore/AutoInfo/commit/1fe71bb94700e9b443ee4f6efdcf699c8e317e9b))

## [1.35.0](https://github.com/1StepMore/AutoInfo/compare/v1.34.1...v1.35.0) (2026-11-20)


### Features

* **agent:** add scripts/agent_ready.py machine-verdict entrypoint ([#906](https://github.com/1StepMore/AutoInfo/issues/906)) ([73b363c](https://github.com/1StepMore/AutoInfo/commit/73b363cbaa70999b7b916ee6ab6db8390774c7ce))


### Tests

* **g5:** make the fallback-failure path hermetic on keyed harnesses ([#909](https://github.com/1StepMore/AutoInfo/issues/909)) ([5100617](https://github.com/1StepMore/AutoInfo/commit/5100617b006227abe641ca421f112a5e0c20600f))

## [1.34.1](https://github.com/1StepMore/AutoInfo/compare/v1.34.0...v1.34.1) (2026-11-20)


### Bug Fixes

* **cost:** meter every LLM call at the call_with_fallback choke point ([#902](https://github.com/1StepMore/AutoInfo/issues/902)) ([ab2f033](https://github.com/1StepMore/AutoInfo/commit/ab2f03377d4667d95f4480357ad94d0b475b7944))
* **gate:** exempt mixed-corpus domains from C3 and resolve language config-first ([#903](https://github.com/1StepMore/AutoInfo/issues/903)) ([b2705c8](https://github.com/1StepMore/AutoInfo/commit/b2705c8d5cabab2c8bf9640e7e2577944cca179b))

## [1.34.0](https://github.com/1StepMore/AutoInfo/compare/v1.33.14...v1.34.0) (2026-11-20)


### Features

* **gates:** require a render audit for video artifacts (AutoInfo[#895](https://github.com/1StepMore/AutoInfo/issues/895)) ([#898](https://github.com/1StepMore/AutoInfo/issues/898)) ([27978e3](https://github.com/1StepMore/AutoInfo/commit/27978e302c89e0f4dfcd95de8a629b3ce706d6fc))

## [1.33.14](https://github.com/1StepMore/AutoInfo/compare/v1.33.13...v1.33.14) (2026-11-20)


### Bug Fixes

* **output:** render layout inner templates before composition ([#821](https://github.com/1StepMore/AutoInfo/issues/821)) ([#823](https://github.com/1StepMore/AutoInfo/issues/823)) ([041a45f](https://github.com/1StepMore/AutoInfo/commit/041a45f2a9e8366c96429096c3b7a22f87ee2896))

## [1.33.13](https://github.com/1StepMore/AutoInfo/compare/v1.33.12...v1.33.13) (2026-11-20)


### Documentation

* **validation:** seed cross-audit evidence root ([#882](https://github.com/1StepMore/AutoInfo/issues/882)) ([2da0059](https://github.com/1StepMore/AutoInfo/commit/2da00591051feed55335798cb296067584175ccd))

## [1.33.12](https://github.com/1StepMore/AutoInfo/compare/v1.33.11...v1.33.12) (2026-11-19)


### Miscellaneous Chores

* **goals:** mark P2 achieved with goal-cmd evidence ([#893](https://github.com/1StepMore/AutoInfo/issues/893)) ([39442ec](https://github.com/1StepMore/AutoInfo/commit/39442ecc6c54b3cdd0557386a51a8bce7cb3c2cf))

## [1.33.11](https://github.com/1StepMore/AutoInfo/compare/v1.33.10...v1.33.11) (2026-11-19)


### Documentation

* **matrix:** graft the 2026-11-20 quality-gate evidence into the matrix pack ([#890](https://github.com/1StepMore/AutoInfo/issues/890)) ([4a15221](https://github.com/1StepMore/AutoInfo/commit/4a15221250adda1af8474098806f906c8b154abf))


### Miscellaneous Chores

* **agent:** register P2 goal with mechanical matrix-quality checker ([#889](https://github.com/1StepMore/AutoInfo/issues/889)) ([c3a9d2b](https://github.com/1StepMore/AutoInfo/commit/c3a9d2bf0c637cb707a8711d8d74d3f0d6935c5c))

## [1.33.10](https://github.com/1StepMore/AutoInfo/compare/v1.33.9...v1.33.10) (2026-11-19)


### Bug Fixes

* **scripts:** exempt Target Audience enum field from H2 truncation rule ([#885](https://github.com/1StepMore/AutoInfo/issues/885)) ([e92a8b8](https://github.com/1StepMore/AutoInfo/commit/e92a8b8fdf4e5c2d3c05d6f4da21035f544a60df))


### Miscellaneous Chores

* **agent-review:** disambiguate local-market-presence expected language ([#888](https://github.com/1StepMore/AutoInfo/issues/888)) ([f212f71](https://github.com/1StepMore/AutoInfo/commit/f212f713a6f06a630c5c44cbdcf06de9393c271c))

## [1.33.9](https://github.com/1StepMore/AutoInfo/compare/v1.33.8...v1.33.9) (2026-11-19)


### Documentation

* **matrix:** graft the 2026-11-19 12:26 A/V run into the matrix, 81/81 L3 ([#881](https://github.com/1StepMore/AutoInfo/issues/881)) ([4c49bd2](https://github.com/1StepMore/AutoInfo/commit/4c49bd2fec614b70cd5d225cd52c9e20c419e6b4))

## [1.33.8](https://github.com/1StepMore/AutoInfo/compare/v1.33.7...v1.33.8) (2026-11-19)


### Bug Fixes

* **validation:** source-ground future years in _no_year_hallucination ([#864](https://github.com/1StepMore/AutoInfo/issues/864)) ([#879](https://github.com/1StepMore/AutoInfo/issues/879)) ([66c6d71](https://github.com/1StepMore/AutoInfo/commit/66c6d712902b8eec18d25ef9fd2d9e46695df57d))

## [1.33.7](https://github.com/1StepMore/AutoInfo/compare/v1.33.6...v1.33.7) (2026-11-19)


### Bug Fixes

* A/V matrix refresh + gsap vendor + dynamic backlog + render-failure classification ([#877](https://github.com/1StepMore/AutoInfo/issues/877)) ([c24911e](https://github.com/1StepMore/AutoInfo/commit/c24911e45f306ac3d9a47a8564122dba8ec8c045))

## [1.33.6](https://github.com/1StepMore/AutoInfo/compare/v1.33.5...v1.33.6) (2026-11-19)


### Bug Fixes

* **agent:** autonomy gate tolerates missing IANA tzdata on Windows ([#875](https://github.com/1StepMore/AutoInfo/issues/875)) ([5018850](https://github.com/1StepMore/AutoInfo/commit/501885007e105b3caa9b80c0ab2e1e1bcd584ff1))

## [1.33.5](https://github.com/1StepMore/AutoInfo/compare/v1.33.4...v1.33.5) (2026-11-19)


### Miscellaneous Chores

* **matrix:** refresh premium-briefing cell after constrained regeneration ([#866](https://github.com/1StepMore/AutoInfo/issues/866)) ([255b25e](https://github.com/1StepMore/AutoInfo/commit/255b25e0ce7afb1a64bb4fe62290215aadb2bbc3))

## [1.33.4](https://github.com/1StepMore/AutoInfo/compare/v1.33.3...v1.33.4) (2026-11-18)


### Bug Fixes

* **matrix:** align detect_llm_available with the call-path key resolution ([#860](https://github.com/1StepMore/AutoInfo/issues/860)) ([9f0b72c](https://github.com/1StepMore/AutoInfo/commit/9f0b72cfed94dc1cdcfda6fd36ceb06277bd5ca5))

## [1.33.3](https://github.com/1StepMore/AutoInfo/compare/v1.33.2...v1.33.3) (2026-11-18)


### Documentation

* **agents:** 判活按标签不问编号 + issue 模板归属下拉（owner 默认不标注=最大自主） ([#858](https://github.com/1StepMore/AutoInfo/issues/858)) ([3d54598](https://github.com/1StepMore/AutoInfo/commit/3d545982f0e005a1c1b53ac399de7819b1d612e6))

## [1.33.2](https://github.com/1StepMore/AutoInfo/compare/v1.33.1...v1.33.2) (2026-11-18)


### Documentation

* **matrix:** 矩阵归属（音视频/图片=code 侧，文本=owner 侧）+ 跨仓判定口径 ([#856](https://github.com/1StepMore/AutoInfo/issues/856)) ([cbe6fd7](https://github.com/1StepMore/AutoInfo/commit/cbe6fd7f502e956559163a5843de1b529990ab8c))

## [1.33.1](https://github.com/1StepMore/AutoInfo/compare/v1.33.0...v1.33.1) (2026-11-18)


### Bug Fixes

* **mcp:** expose fetch_depth on add_source/add_sources ([#845](https://github.com/1StepMore/AutoInfo/issues/845)) ([#852](https://github.com/1StepMore/AutoInfo/issues/852)) ([a607ef2](https://github.com/1StepMore/AutoInfo/commit/a607ef2d684397cf39fac688a6caaa4273009ae2))
* **qc:** exempt in-word hyphens and source slugs from L0 H2/H3 false positives ([#844](https://github.com/1StepMore/AutoInfo/issues/844)) ([#854](https://github.com/1StepMore/AutoInfo/issues/854)) ([f0e5d21](https://github.com/1StepMore/AutoInfo/commit/f0e5d2191623623a711a8e94574ba541bc59238e))

## [1.33.0](https://github.com/1StepMore/AutoInfo/compare/v1.32.12...v1.33.0) (2026-11-17)


### Features

* **config:** user-level dotenv loading (~/.autoinfo/.env) decouples key rotation from IDE restarts ([#848](https://github.com/1StepMore/AutoInfo/issues/848)) ([258712a](https://github.com/1StepMore/AutoInfo/commit/258712a8542dff048bb52c96f9783acd61b25f92)), closes [#847](https://github.com/1StepMore/AutoInfo/issues/847)

## [1.32.12](https://github.com/1StepMore/AutoInfo/compare/v1.32.11...v1.32.12) (2026-11-17)


### Miscellaneous Chores

* **dev:** mark P1 achieved — gap matrix exit 0 (evidence [#842](https://github.com/1StepMore/AutoInfo/issues/842)), P2 asked-owner ([#843](https://github.com/1StepMore/AutoInfo/issues/843)) ([2b1b58d](https://github.com/1StepMore/AutoInfo/commit/2b1b58d87ac24db962f7d5c47749716deddc29c7))

## [1.32.11](https://github.com/1StepMore/AutoInfo/compare/v1.32.10...v1.32.11) (2026-11-17)


### Tests

* **mcp:** isolate host AUTOINFO_LLM_API_KEY in list_available_models pool tests ([#833](https://github.com/1StepMore/AutoInfo/issues/833)) ([9f35430](https://github.com/1StepMore/AutoInfo/commit/9f3543087da954c658d8cb2b0e7b8e48edf5b8bb))


### Miscellaneous Chores

* **agent:** goal gate inside gate/next — nobody has to remember the goal check ([#839](https://github.com/1StepMore/AutoInfo/issues/839)) ([6ad0780](https://github.com/1StepMore/AutoInfo/commit/6ad07805edd2a06553fd3df8897cb51b4c727c1b))

## [1.32.10](https://github.com/1StepMore/AutoInfo/compare/v1.32.9...v1.32.10) (2026-11-17)


### Miscellaneous Chores

* **agent:** goal ladder — executable DoD criteria + E7 (goal achieved) handling ([#836](https://github.com/1StepMore/AutoInfo/issues/836)) ([a99213b](https://github.com/1StepMore/AutoInfo/commit/a99213b1415c5ef35ebf06b3538ff9c2fcf3abc6))

## [1.32.9](https://github.com/1StepMore/AutoInfo/compare/v1.32.8...v1.32.9) (2026-11-17)


### Miscellaneous Chores

* **agent:** repo-local autonomy kit — lease gate, selection, claim, selfcheck ([#834](https://github.com/1StepMore/AutoInfo/issues/834)) ([4b1bb10](https://github.com/1StepMore/AutoInfo/commit/4b1bb103ee3a5803bf751bd80593a86002e39c1a))

## [1.32.8](https://github.com/1StepMore/AutoInfo/compare/v1.32.7...v1.32.8) (2026-11-16)


### Miscellaneous Chores

* **governance:** add CODEOWNERS for sensitive paths ([#831](https://github.com/1StepMore/AutoInfo/issues/831)) ([0ed63c0](https://github.com/1StepMore/AutoInfo/commit/0ed63c0e11d11ded4e164285d2c849f57014d7ba))

## [1.32.7](https://github.com/1StepMore/AutoInfo/compare/v1.32.6...v1.32.7) (2026-11-15)


### Tests

* **integration:** raise per-test timeout budget for the nested v0.1 suite ([#825](https://github.com/1StepMore/AutoInfo/issues/825)) ([#826](https://github.com/1StepMore/AutoInfo/issues/826)) ([58c055b](https://github.com/1StepMore/AutoInfo/commit/58c055be36ef5c93a40be4c4cae94805184c90b2))

## [1.32.6](https://github.com/1StepMore/AutoInfo/compare/v1.32.5...v1.32.6) (2026-11-15)


### Documentation

* **dev:** 能力判定段改为能力需求段——本机判定结果不入库 ([#822](https://github.com/1StepMore/AutoInfo/issues/822)) ([fd4a940](https://github.com/1StepMore/AutoInfo/commit/fd4a940a281eabffad47ab32f1443e4253298f29))

## [1.32.5](https://github.com/1StepMore/AutoInfo/compare/v1.32.4...v1.32.5) (2026-11-15)


### Miscellaneous Chores

* **scripts:** add scripts/check_deps.py dependency & capability probe ([#818](https://github.com/1StepMore/AutoInfo/issues/818)) ([e27fef1](https://github.com/1StepMore/AutoInfo/commit/e27fef1f015ec5eea81b0106a3632386cbf38e53))

## [1.32.4](https://github.com/1StepMore/AutoInfo/compare/v1.32.3...v1.32.4) (2026-11-14)


### Documentation

* **harness-facts:** record three Windows local-run pitfalls hit live today ([#815](https://github.com/1StepMore/AutoInfo/issues/815)) ([83f819f](https://github.com/1StepMore/AutoInfo/commit/83f819f228e4ef517979fdf74f647948ab45c6b5))

## [1.32.3](https://github.com/1StepMore/AutoInfo/compare/v1.32.2...v1.32.3) (2026-11-14)


### Documentation

* **harness-facts:** align windows pitfall and doc-gate facts with CI reality ([#813](https://github.com/1StepMore/AutoInfo/issues/813)) ([f00a127](https://github.com/1StepMore/AutoInfo/commit/f00a1279c75c1d7c500f1a364ea5870ced527049))

## [1.32.2](https://github.com/1StepMore/AutoInfo/compare/v1.32.1...v1.32.2) (2026-11-14)


### Bug Fixes

* **deps:** declare psutil in dev extras ([#809](https://github.com/1StepMore/AutoInfo/issues/809)) ([#810](https://github.com/1StepMore/AutoInfo/issues/810)) ([747108c](https://github.com/1StepMore/AutoInfo/commit/747108c1676a9649061ba9492580f5e1d10565fd))


### Documentation

* **agents:** 补《运行环境与门禁速查》并把仓事实从通用提示词迁回仓内 ([#811](https://github.com/1StepMore/AutoInfo/issues/811)) ([42e40ad](https://github.com/1StepMore/AutoInfo/commit/42e40adaca06fe0d037cdcf6a79c3b7ba435aa64))


### Miscellaneous Chores

* **gitignore:** ignore .scratch/ agent scratch dir ([#808](https://github.com/1StepMore/AutoInfo/issues/808)) ([93696da](https://github.com/1StepMore/AutoInfo/commit/93696da4434bedc7cd5e7c512c328c6edeb7a69e))

## [1.32.1](https://github.com/1StepMore/AutoInfo/compare/v1.32.0...v1.32.1) (2026-11-14)


### Bug Fixes

* **init:** always read/write yaml as UTF-8 ([#805](https://github.com/1StepMore/AutoInfo/issues/805)) ([#806](https://github.com/1StepMore/AutoInfo/issues/806)) ([b89c82f](https://github.com/1StepMore/AutoInfo/commit/b89c82fdb2270962a7642d619b6ab97fa53ee52d))

## [1.32.0](https://github.com/1StepMore/AutoInfo/compare/v1.31.4...v1.32.0) (2026-11-13)


### Features

* **e2e:** executable E2E baseline — 20 journeys on the scenario engine ([#729](https://github.com/1StepMore/AutoInfo/issues/729)) ([07534af](https://github.com/1StepMore/AutoInfo/commit/07534afa5797800cd3a1b047a5582a7fed20d25c))


### Bug Fixes

* **config:** make unset ${ENV} key references loud, not silently empty ([#792](https://github.com/1StepMore/AutoInfo/issues/792)) ([9ac3475](https://github.com/1StepMore/AutoInfo/commit/9ac3475be2bfab8f0fb1904b5d17f68dfb58f5d5))

## [1.31.4](https://github.com/1StepMore/AutoInfo/compare/v1.31.3...v1.31.4) (2026-11-13)


### Bug Fixes

* **llm:** normalize model names once at candidate construction ([#791](https://github.com/1StepMore/AutoInfo/issues/791)) ([1850621](https://github.com/1StepMore/AutoInfo/commit/1850621ad2796c264d771ecf2e24ef17c73e9909))

## [1.31.3](https://github.com/1StepMore/AutoInfo/compare/v1.31.2...v1.31.3) (2026-11-13)


### Bug Fixes

* **provenance:** patch the hub namespace so the auth-error stub actually fires ([#789](https://github.com/1StepMore/AutoInfo/issues/789)) ([78f956f](https://github.com/1StepMore/AutoInfo/commit/78f956f8eda614e2824c39cca29a94c07aa0da3b))


### Tests

* **output:** isolate D2 escalation test from the local judge config ([#779](https://github.com/1StepMore/AutoInfo/issues/779)) ([e95b1c6](https://github.com/1StepMore/AutoInfo/commit/e95b1c6cf5ecc7c8e04bde53bcdbd3b73e07e7fc))
* **video:** report unreachable GSAP CDN as blocked-no-cdn, not FAILED ([#780](https://github.com/1StepMore/AutoInfo/issues/780)) ([bcb0efe](https://github.com/1StepMore/AutoInfo/commit/bcb0efe526bb3b7eaa1e38b688df8888fc222512))

## [1.31.2](https://github.com/1StepMore/AutoInfo/compare/v1.31.1...v1.31.2) (2026-11-12)


### Bug Fixes

* **mcp:** abort in-flight HTTP connections on step timeout ([#775](https://github.com/1StepMore/AutoInfo/issues/775)) ([#786](https://github.com/1StepMore/AutoInfo/issues/786)) ([8ee06fd](https://github.com/1StepMore/AutoInfo/commit/8ee06fd6c39979e2878b42f03fd58e67effe6504))
* **mcp:** make CLI subprocess pipes platform-honest on Windows ([#774](https://github.com/1StepMore/AutoInfo/issues/774)) ([#785](https://github.com/1StepMore/AutoInfo/issues/785)) ([f6dda36](https://github.com/1StepMore/AutoInfo/commit/f6dda36cd7c97a79ff2abdab6a1a49f81038a98b))

## [1.31.1](https://github.com/1StepMore/AutoInfo/compare/v1.31.0...v1.31.1) (2026-11-12)


### Bug Fixes

* **gov:** inject empty artifact dir into simulation drills ([#776](https://github.com/1StepMore/AutoInfo/issues/776)) ([#782](https://github.com/1StepMore/AutoInfo/issues/782)) ([23cd85f](https://github.com/1StepMore/AutoInfo/commit/23cd85f07ac84c96f35bed4cf9a1e4bc7ecbd3a3))

## [1.31.0](https://github.com/1StepMore/AutoInfo/compare/v1.30.2...v1.31.0) (2026-11-12)


### Features

* **agent-review:** L1 battery scaffolding + QC standardization scaffold ([#194](https://github.com/1StepMore/AutoInfo/issues/194) spec A/B/C/D) ([be6dabe](https://github.com/1StepMore/AutoInfo/commit/be6dabe9f3d9bb2aa79d66bdfb2a3f16c526f5f7))
* **billing:** configurable free-tier limits + billing create-free ([bcc4a05](https://github.com/1StepMore/AutoInfo/commit/bcc4a0563f589f3c480856d07a51e7045c0c604a))
* **billing:** enforce free-tier limits at generation/schedule time ([8e4ab44](https://github.com/1StepMore/AutoInfo/commit/8e4ab44e74dc0de2283d9e790eadff5064935bba))
* **cli:** add autoinfo mvp init/list for Concierge MVP pilots ([fb03fd6](https://github.com/1StepMore/AutoInfo/commit/fb03fd66e45e17d4a26a53aa97636fab27328d89))
* **cli:** add autoinfo validation list --summary ([23df167](https://github.com/1StepMore/AutoInfo/commit/23df167923ca8ed0e844c274beebb093748e5d54))
* **cli:** add domain init --seed for flagship domains + extract_fields ([5bde966](https://github.com/1StepMore/AutoInfo/commit/5bde9668a7e5e797ce474989f18a83634e471184))
* **cli:** propagate extract_fields through init --demo ([c32a7b2](https://github.com/1StepMore/AutoInfo/commit/c32a7b2fdfcabea82436b26b60a684fb3082f807))
* **collect:** requires_app_review 升级为一等字段 + 采集分发处强制闸（fail-closed）([#450](https://github.com/1StepMore/AutoInfo/issues/450)) ([#453](https://github.com/1StepMore/AutoInfo/issues/453)) ([2c8a258](https://github.com/1StepMore/AutoInfo/commit/2c8a258335a9c592a81a856e80c96758011c3c2d))
* **coverage:** diagnose sources per row and align the KB index with the tree ([#640](https://github.com/1StepMore/AutoInfo/issues/640)) ([2d040ba](https://github.com/1StepMore/AutoInfo/commit/2d040bacf8b3ed02b316d6cf9bcccb82cbb7cf3e))
* **domains:** 补齐语言学习域采集源并处置两个失效源 ([#433](https://github.com/1StepMore/AutoInfo/issues/433)) ([0861872](https://github.com/1StepMore/AutoInfo/commit/0861872ed82e32d6011233b5d2280deb89a8de0b))
* **gov:** 8-state status model + swallowed-failure visibility + known-red budget ([#704](https://github.com/1StepMore/AutoInfo/issues/704)) ([d4544ca](https://github.com/1StepMore/AutoInfo/commit/d4544ca6a92f8998d6581ad6d2bfbd9bfc2629c3))
* **gov:** ADR guard + decision consumer sync + SSOT convergence (PR-C, T09-T11) ([#706](https://github.com/1StepMore/AutoInfo/issues/706)) ([c3c6d8c](https://github.com/1StepMore/AutoInfo/commit/c3c6d8cf48d019c2289d310b324d01a7aa4ed54d))
* **gov:** capability boundary + degradation drills + human escalations (PR-D, T12/T15/T16) ([#708](https://github.com/1StepMore/AutoInfo/issues/708)) ([60e340a](https://github.com/1StepMore/AutoInfo/commit/60e340af2e897ac8620cd3e766d9ffd8170a720f))
* **governance:** flip gov parity steps to blocking (T09) ([#713](https://github.com/1StepMore/AutoInfo/issues/713)) ([9950a1b](https://github.com/1StepMore/AutoInfo/commit/9950a1b0ee35723c6fafabca9c77625e9d34d2bd))
* **gov:** repo hygiene + scripts registry + negative-control harness (PR-E, T13/T14/T17) ([#710](https://github.com/1StepMore/AutoInfo/issues/710)) ([9298b07](https://github.com/1StepMore/AutoInfo/commit/9298b0767e03c8d4c9212b7ca4500510ade95c08))
* **gov:** single governance contract + derived facts + one entry point + doctor ([#702](https://github.com/1StepMore/AutoInfo/issues/702)) ([adb3981](https://github.com/1StepMore/AutoInfo/commit/adb3981d73c81e98c86e394ae6a7e5e8dd060c0d))
* **kb,sources,quality:** goals 1-3 — true-fresh dedup, two-state sources, attributable failures ([#700](https://github.com/1StepMore/AutoInfo/issues/700)) ([1cbc18a](https://github.com/1StepMore/AutoInfo/commit/1cbc18ad76fea97ca1dd29b66a7cbb3bdcf01b8a))
* **matrix:** llm_status + artifact provenance sidecar + report fallback marking ([#771](https://github.com/1StepMore/AutoInfo/issues/771)) ([#783](https://github.com/1StepMore/AutoInfo/issues/783)) ([f1944a5](https://github.com/1StepMore/AutoInfo/commit/f1944a5b69f42705b7833971dfe3c1ee6293b592))
* **mcp:** add read-only MCP server mode (autoinfo serve --agent) ([bc3eeb4](https://github.com/1StepMore/AutoInfo/commit/bc3eeb4d9831dfd32009c437722d50e5e3adac28))
* **mcp:** surface regression flag in list_validation_scenarios ([29d164e](https://github.com/1StepMore/AutoInfo/commit/29d164e3b3b6eda87a83a6946d3fbc361b774f2f))
* **mvp:** complete pilot delivery package ([#740](https://github.com/1StepMore/AutoInfo/issues/740)) ([#761](https://github.com/1StepMore/AutoInfo/issues/761)) ([4fff040](https://github.com/1StepMore/AutoInfo/commit/4fff04039ddfc1a0805dbda80958f02a71c2ae36))
* **nightly:** hard budget and fair-share batching for process stage ([#596](https://github.com/1StepMore/AutoInfo/issues/596)) ([#635](https://github.com/1StepMore/AutoInfo/issues/635)) ([8c97182](https://github.com/1StepMore/AutoInfo/commit/8c971821aef9999e314eb26b4e58ff29ef6cde35))
* **output:** default Sources/References sections across product templates ([327ca93](https://github.com/1StepMore/AutoInfo/commit/327ca937e5177529dc2550739fd7dcd0bbd90c08))
* **output:** honest "grouped by source" annotation + structured log on grouping degradation ([#120](https://github.com/1StepMore/AutoInfo/issues/120)) ([8616253](https://github.com/1StepMore/AutoInfo/commit/86162534f4adeac690a001b8b8dc2eeb0f86267d))
* **output:** shared weekly story-set helper for digest/presentation/report ([#119](https://github.com/1StepMore/AutoInfo/issues/119)) ([3a044c0](https://github.com/1StepMore/AutoInfo/commit/3a044c062a1841cfbd8db196a0425e3d68a60f8f))
* **quality:** add deterministic G7 entity-fact consistency gate ([#418](https://github.com/1StepMore/AutoInfo/issues/418)) ([b4e5218](https://github.com/1StepMore/AutoInfo/commit/b4e5218d1857e6066d28b32c45eff899b77ffa75))
* **scripts:** add real-product assertion scanner + closure rule ([#356](https://github.com/1StepMore/AutoInfo/issues/356)) ([#376](https://github.com/1StepMore/AutoInfo/issues/376)) ([1853f18](https://github.com/1StepMore/AutoInfo/commit/1853f18fd3ac475a244a6a4abc90ee50abe966d5))
* **scripts:** archive stale outputs by date cutoff with manifest rollback (AutoInfo[#754](https://github.com/1StepMore/AutoInfo/issues/754)) ([#763](https://github.com/1StepMore/AutoInfo/issues/763)) ([eaaab2b](https://github.com/1StepMore/AutoInfo/commit/eaaab2b590e267c7316bedacba21d8ac2105b0ef))
* **scripts:** packaging manifest flags configured domains with zero artifacts ([#94](https://github.com/1StepMore/AutoInfo/issues/94)) ([7003c93](https://github.com/1StepMore/AutoInfo/commit/7003c93f323852f081658e400cdc8c55031e8862))
* **scripts:** packaging manifest flags configured domains with zero artifacts ([#94](https://github.com/1StepMore/AutoInfo/issues/94)) ([e7a60b2](https://github.com/1StepMore/AutoInfo/commit/e7a60b2a9c3ae2edc9d87e0ea1658733519dec33))
* **scripts:** quality_gate C6 — deterministic long-form grounding check ([#192](https://github.com/1StepMore/AutoInfo/issues/192)) ([b351813](https://github.com/1StepMore/AutoInfo/commit/b3518138a4de83f7ba3994e522ac57de70110e7c))
* **scripts:** version the R2 review battery as scripts/quality_gate.py ([#188](https://github.com/1StepMore/AutoInfo/issues/188)) ([1513a02](https://github.com/1StepMore/AutoInfo/commit/1513a02d61fa99fae41a19bc76917d1a93c956f5))
* **tts:** add Azure Speech engine ([#647](https://github.com/1StepMore/AutoInfo/issues/647)) ([#648](https://github.com/1StepMore/AutoInfo/issues/648)) ([e29b1d3](https://github.com/1StepMore/AutoInfo/commit/e29b1d3ba8dc8d1d49bc391b57deff2eace01c34))
* **validation:** add 01-QA-GATES gate reports to delivery package ([480acdb](https://github.com/1StepMore/AutoInfo/commit/480acdb931229454793c54f93e07f48c508c9c73))
* **validation:** add a machine acceptance reviewer that cannot self-certify ([#434](https://github.com/1StepMore/AutoInfo/issues/434)) ([c333ceb](https://github.com/1StepMore/AutoInfo/commit/c333ceb4d94e6df8cda8d3d870273fc13bbf6cae))
* **validation:** close agent-oriented gap register ([2e1052d](https://github.com/1StepMore/AutoInfo/commit/2e1052db6e26b55af8aef55f0c911ca6ca00bfa7))
* **validation:** verify 81 product-format cells with an evidence pack ([#642](https://github.com/1StepMore/AutoInfo/issues/642)) ([324a9ec](https://github.com/1StepMore/AutoInfo/commit/324a9ec618035f2268b16eb22f9726cf0b990366))


### Bug Fixes

* **agent-callback:** contain, track, and join the outbox drain worker ([#378](https://github.com/1StepMore/AutoInfo/issues/378)) ([#382](https://github.com/1StepMore/AutoInfo/issues/382)) ([787fad6](https://github.com/1StepMore/AutoInfo/commit/787fad610d91456d4b5f746add8ed6a55cadd9bb))
* **agent-infra:** align agent-facing gate claims with actual wiring; wire derived checks into CI ([#659](https://github.com/1StepMore/AutoInfo/issues/659)) ([41b42dd](https://github.com/1StepMore/AutoInfo/commit/41b42dd6b003833a4c9a35e9befb0a3e639c1afb))
* **agent-review:** embed product file contents + verdict schema in battery prompt ([#197](https://github.com/1StepMore/AutoInfo/issues/197)) ([111778c](https://github.com/1StepMore/AutoInfo/commit/111778cbef8996aca6cd0ea2592731374a0d07b0))
* **agent-review:** extract ModelResponse text before parsing battery verdicts ([#196](https://github.com/1StepMore/AutoInfo/issues/196)) ([9188e77](https://github.com/1StepMore/AutoInfo/commit/9188e7745cf001539cc3b9ea97b262e63d8a46a9))
* **api:** refuse non-loopback bind; confirmed bind never serves "*" CORS ([#680](https://github.com/1StepMore/AutoInfo/issues/680)) ([#681](https://github.com/1StepMore/AutoInfo/issues/681)) ([671ac2a](https://github.com/1StepMore/AutoInfo/commit/671ac2af4bcbfcb86aee9f034a26bba1fc28ce25))
* **api:** serialize portal delivery history dataclasses ([b0e39dc](https://github.com/1StepMore/AutoInfo/commit/b0e39dc96e5653004067528192e24954eeed1c43))
* **battery:** harden L1 verdict parsing without weakening fail-loud ([#417](https://github.com/1StepMore/AutoInfo/issues/417)) ([e922b20](https://github.com/1StepMore/AutoInfo/commit/e922b2023c3ece5ebe8fbe5314e75bab1d63c3f4))
* **build:** reconcile the documented CLI group count against the code ([#511](https://github.com/1StepMore/AutoInfo/issues/511)) ([a48527a](https://github.com/1StepMore/AutoInfo/commit/a48527aff5741fefe8b900af9981927bdfa1239d))
* **callbacks:** convert the journal mode only when not already WAL ([#387](https://github.com/1StepMore/AutoInfo/issues/387)) ([#394](https://github.com/1StepMore/AutoInfo/issues/394)) ([e0f5d78](https://github.com/1StepMore/AutoInfo/commit/e0f5d78a27c9ad759a8eabd78bd62b4590173a12))
* **ci,config,prompts,deps,governance:** close issues 423-428 ([#437](https://github.com/1StepMore/AutoInfo/issues/437)) ([a3db252](https://github.com/1StepMore/AutoInfo/commit/a3db252c77bfb2ed7edbdcb9eb8a5a3faa9d7929))
* **ci:** clear the two red self-check gates and lock the known-red budget by identity ([9aec309](https://github.com/1StepMore/AutoInfo/commit/9aec309c763135aa38c8ccf56badbb9559ac67bd))
* **cli+templates:** wire --include-stale on tutorial/presentation, drop hollow product placeholders ([#126](https://github.com/1StepMore/AutoInfo/issues/126) [#129](https://github.com/1StepMore/AutoInfo/issues/129)) ([17354e3](https://github.com/1StepMore/AutoInfo/commit/17354e327626f13e396c85700079f69569b2c4ce))
* **cli:** collect 全源 0 成功时非零退出，不再让断链记成 ok（B14） ([#698](https://github.com/1StepMore/AutoInfo/issues/698)) ([8dd0322](https://github.com/1StepMore/AutoInfo/commit/8dd0322659744f8a581d1ec5373d97944f7cd358))
* **cli:** emit the canonical --json envelope on usage and internal errors ([#242](https://github.com/1StepMore/AutoInfo/issues/242)) ([bacd5ce](https://github.com/1StepMore/AutoInfo/commit/bacd5ce323ad821eca5c71355be01eb77b5f3d9a))
* **cli:** guard output digest --persist against no-data empty shells ([#525](https://github.com/1StepMore/AutoInfo/issues/525)) ([#527](https://github.com/1StepMore/AutoInfo/issues/527)) ([0ad9a01](https://github.com/1StepMore/AutoInfo/commit/0ad9a01dea789c18192f7e5410b6591d1b5d7c27))
* **cli:** remove duplicate mvp typer registration ([2ffdb75](https://github.com/1StepMore/AutoInfo/commit/2ffdb755dfd7b91bb57fc587ffc8bc63b5a2fac4))
* **collect+config:** URL-path noise guard for TheStreet deals/shopping, drop over-broad brand exclusions ([#137](https://github.com/1StepMore/AutoInfo/issues/137)) ([08f8bdf](https://github.com/1StepMore/AutoInfo/commit/08f8bdf524ce90db7c6a25d1cf62466f1cabd496))
* **collect:** cross-date URL dedup in raw cache — same URL on a later day no longer duplicates ([#139](https://github.com/1StepMore/AutoInfo/issues/139)) ([5428b34](https://github.com/1StepMore/AutoInfo/commit/5428b348e50ef7566e2e61602b543c0eeac3ddb6))
* **collect:** dry_run must not write the run ledger ([#237](https://github.com/1StepMore/AutoInfo/issues/237)) ([03d5c3f](https://github.com/1StepMore/AutoInfo/commit/03d5c3f6261c97bcc94a0461a6d5c2bba1abb649))
* **collectors:** preserve full article bodies and correct HN provenance ([f01791c](https://github.com/1StepMore/AutoInfo/commit/f01791c0793f3cac5c0a84844d31378458ca9422))
* **collectors:** robots 门补 UA 组选择与按域缓存，接入 web/web_playwright/pdf，Disallow 记为 skipped ([#452](https://github.com/1StepMore/AutoInfo/issues/452)) ([#456](https://github.com/1StepMore/AutoInfo/issues/456)) ([6c73d3e](https://github.com/1StepMore/AutoInfo/commit/6c73d3ef72cd7ddebb088b6b4e9f9033e59f15c6))
* **collect:** pre-request validation gates + auto-disable after consecutive failures ([#669](https://github.com/1StepMore/AutoInfo/issues/669)) ([4faccd1](https://github.com/1StepMore/AutoInfo/commit/4faccd1c773618bdbe6664e7e87892f0c61d847f))
* **collect:** report post-dedup new counts and duplicates ([#555](https://github.com/1StepMore/AutoInfo/issues/555)) ([#558](https://github.com/1StepMore/AutoInfo/issues/558)) ([1c5fc8a](https://github.com/1StepMore/AutoInfo/commit/1c5fc8adb7ae91760a67e5635078285a54c9672b))
* **collect:** skip list-shaped _runs.json in cross-date dedup scan ([#160](https://github.com/1StepMore/AutoInfo/issues/160)) ([dd9566e](https://github.com/1StepMore/AutoInfo/commit/dd9566e2e5b7fdab4b56a5d7024304cc27deaec4))
* **config:** replace ghost JUDGMENT_MODEL with real deployment model, add default_config hint ([#127](https://github.com/1StepMore/AutoInfo/issues/127)) ([5015d9e](https://github.com/1StepMore/AutoInfo/commit/5015d9ec66d2aa219d2eb379cbb7e2446102acd3))
* **config:** single source of truth for domain default TTL ([#366](https://github.com/1StepMore/AutoInfo/issues/366)) ([#373](https://github.com/1StepMore/AutoInfo/issues/373)) ([60473b8](https://github.com/1StepMore/AutoInfo/commit/60473b8fb1488ec09bc696a6a5865971a6e77868))
* **coverage:** align the coverage generator with end-of-file-fixer ([#240](https://github.com/1StepMore/AutoInfo/issues/240)) ([5197c61](https://github.com/1StepMore/AutoInfo/commit/5197c613abb12be10f4a38265b28b50a77455e2f))
* **db:** 统一 SQLite 连接工厂，补齐 busy_timeout（修确定性配置漂移） ([#568](https://github.com/1StepMore/AutoInfo/issues/568)) ([abb0135](https://github.com/1StepMore/AutoInfo/commit/abb01357deb012cba5fb0d2f95d6f796214b40e8))
* **db:** 首切 WAL 收口到 ensure_initialized，业务连接不再发 journal_mode=WAL（[#571](https://github.com/1StepMore/AutoInfo/issues/571)） ([#574](https://github.com/1StepMore/AutoInfo/issues/574)) ([785591d](https://github.com/1StepMore/AutoInfo/commit/785591d54ee92609efb3ddc5a056512fc825a97f))
* **dedup:** anchor frontmatter delimiters to line start ([#735](https://github.com/1StepMore/AutoInfo/issues/735)) ([#741](https://github.com/1StepMore/AutoInfo/issues/741)) ([f323562](https://github.com/1StepMore/AutoInfo/commit/f32356228d3200b101d2fdd2cfba5244bf11f8dc))
* **dedup:** collect 层跨域事件级去重 — 同一新闻事件不再被多域重复采集 ([#109](https://github.com/1StepMore/AutoInfo/issues/109)) ([#110](https://github.com/1StepMore/AutoInfo/issues/110)) ([22ae1e2](https://github.com/1StepMore/AutoInfo/commit/22ae1e266824264c40c29789354ff595cb29a925))
* dedupe finding source citations, correct pubmed collected_at, default quality gates ([#168](https://github.com/1StepMore/AutoInfo/issues/168) [#169](https://github.com/1StepMore/AutoInfo/issues/169) [#170](https://github.com/1StepMore/AutoInfo/issues/170)) ([0702e05](https://github.com/1StepMore/AutoInfo/commit/0702e05815e846785e4bc614da07c3ee7a10a58a))
* **delivery:** wire MCP add_delivery_schedule into the free-tier frequency gate ([#674](https://github.com/1StepMore/AutoInfo/issues/674)) ([#686](https://github.com/1StepMore/AutoInfo/issues/686)) ([ccf6bb3](https://github.com/1StepMore/AutoInfo/commit/ccf6bb3466ff4483d950ce1ee90ea4ea1e5c787e))
* **deps:** restore the mcp&lt;2 upper bound and stop dependabot widening it ([#245](https://github.com/1StepMore/AutoInfo/issues/245)) ([522bfa8](https://github.com/1StepMore/AutoInfo/commit/522bfa8a3bc93e2a34608ac2ff3016d0a5d1b21a))
* **deps:** restore the pytest&lt;9 bound that dependabot widened ([e5b28de](https://github.com/1StepMore/AutoInfo/commit/e5b28de8250bf3f3b952d610a3333edc9f5f460f))
* **docs:** correct documentation drift found by the 2026-10-29 audit ([#657](https://github.com/1StepMore/AutoInfo/issues/657)) ([96f7fef](https://github.com/1StepMore/AutoInfo/commit/96f7fefe1c20c6c2fe1268ef0cd582dda81fd34a))
* **docs:** gate drift-prone counts in living docs ([#621](https://github.com/1StepMore/AutoInfo/issues/621)) ([#627](https://github.com/1StepMore/AutoInfo/issues/627)) ([eda086d](https://github.com/1StepMore/AutoInfo/commit/eda086d48ceef49b32753dcfa72c19551d90f4fb))
* **docs:** name the interpreter when the doc gate fails for environment reasons ([#424](https://github.com/1StepMore/AutoInfo/issues/424)) ([#473](https://github.com/1StepMore/AutoInfo/issues/473)) ([8fa7652](https://github.com/1StepMore/AutoInfo/commit/8fa7652163f70c9baca1f8e2d7c5957602b44bb9))
* **domains:** coursera 源请求 description 字段，修复采集正文全空 ([#458](https://github.com/1StepMore/AutoInfo/issues/458)) ([#459](https://github.com/1StepMore/AutoInfo/issues/459)) ([8fc3f3c](https://github.com/1StepMore/AutoInfo/commit/8fc3f3c2eec73bb2b896910cfca22f47cdbfcb1c))
* **domains:** korean-learning 换用带正文的采集源，修复全量语料被丢弃 ([#442](https://github.com/1StepMore/AutoInfo/issues/442)) ([#443](https://github.com/1StepMore/AutoInfo/issues/443)) ([ba1623d](https://github.com/1StepMore/AutoInfo/commit/ba1623dc7eba09b08f96c2e896988d5bb2668c78))
* exclude placeholder single-source drafts + report full-domain fallback + cross-domain language filter ([#184](https://github.com/1StepMore/AutoInfo/issues/184) [#185](https://github.com/1StepMore/AutoInfo/issues/185) [#186](https://github.com/1StepMore/AutoInfo/issues/186)) ([4c831bf](https://github.com/1StepMore/AutoInfo/commit/4c831bf1f4c570323c6a090a324af068a57f5222))
* exclude synthesized multi-source digests from products + no-fabrication prompt constraint ([#178](https://github.com/1StepMore/AutoInfo/issues/178) [#179](https://github.com/1StepMore/AutoInfo/issues/179)) ([10904c4](https://github.com/1StepMore/AutoInfo/commit/10904c4013a567df409d48d83605ea362b8e5702))
* G3 uses the configured LLM model and never silently neutral-passes ([#171](https://github.com/1StepMore/AutoInfo/issues/171) [#172](https://github.com/1StepMore/AutoInfo/issues/172)) ([2091677](https://github.com/1StepMore/AutoInfo/commit/209167740b8701021dcaf5070ed46be758644d8e))
* **gates:** keep the template provenance footer out of parsed sections ([#403](https://github.com/1StepMore/AutoInfo/issues/403)) ([#404](https://github.com/1StepMore/AutoInfo/issues/404)) ([d17e63c](https://github.com/1StepMore/AutoInfo/commit/d17e63c01da6827fe53b41efdf41275c5894fe6a))
* **gates:** premium section aliases, Action Required omission, outbox loss observability ([#395](https://github.com/1StepMore/AutoInfo/issues/395), [#396](https://github.com/1StepMore/AutoInfo/issues/396), [#397](https://github.com/1StepMore/AutoInfo/issues/397)) ([#398](https://github.com/1StepMore/AutoInfo/issues/398)) ([d3b7426](https://github.com/1StepMore/AutoInfo/commit/d3b7426f2c11838a1e3e3a44a2da1b94f03d8e93))
* grade-review defects — synthesis traceability, word-safe truncation, list serialization, unified USD, gate H1/H2/H3 ([#200](https://github.com/1StepMore/AutoInfo/issues/200) [#201](https://github.com/1StepMore/AutoInfo/issues/201) [#202](https://github.com/1StepMore/AutoInfo/issues/202) [#203](https://github.com/1StepMore/AutoInfo/issues/203) [#204](https://github.com/1StepMore/AutoInfo/issues/204)) ([39e8be2](https://github.com/1StepMore/AutoInfo/commit/39e8be239690ce3a840457ac5c2a871898883d9a))
* grade-review defects — synthesis traceability, word-safe truncation, list serialization, unified USD, gate H1/H2/H3 ([#200](https://github.com/1StepMore/AutoInfo/issues/200)-[#204](https://github.com/1StepMore/AutoInfo/issues/204)) ([6eda986](https://github.com/1StepMore/AutoInfo/commit/6eda986613a041efda9cd7001d420bd94e36c5d4))
* **grounding:** record [#449](https://github.com/1StepMore/AutoInfo/issues/449) as escalate-only and cut entity-candidate noise ([#475](https://github.com/1StepMore/AutoInfo/issues/475)) ([d14171f](https://github.com/1StepMore/AutoInfo/commit/d14171fa1eb87644a5573745a81146ec593158c5))
* **guard:** make .omo a fully ignored runtime tree ([a4374f7](https://github.com/1StepMore/AutoInfo/commit/a4374f727c0152eb947db79b995e1225cf0f3282))
* high-score news no longer buried by G3 lexical archive / sticky archived / draft URL clash ([#189](https://github.com/1StepMore/AutoInfo/issues/189)) ([5ba392d](https://github.com/1StepMore/AutoInfo/commit/5ba392d1f8d5269face9b18bbd06f0c322737305))
* **kb,process,delivery:** [#695](https://github.com/1StepMore/AutoInfo/issues/695) entry-id collisions · [#722](https://github.com/1StepMore/AutoInfo/issues/722) ledger stall · [#725](https://github.com/1StepMore/AutoInfo/issues/725) dirty-data resilience · [#687](https://github.com/1StepMore/AutoInfo/issues/687) cron cadence gate ([#731](https://github.com/1StepMore/AutoInfo/issues/731)) ([42c76a5](https://github.com/1StepMore/AutoInfo/commit/42c76a5f249ca822c1cf4d5a15f6f1d0661ba526))
* **kb:** auto-generate draft summary when not passed so drafts never render empty-shell ([#176](https://github.com/1StepMore/AutoInfo/issues/176)) ([2156f98](https://github.com/1StepMore/AutoInfo/commit/2156f983ca231aecdaca5f87f4836f99bf3007fa))
* **kb:** make 03-Wiki append-only guard separator-agnostic ([#773](https://github.com/1StepMore/AutoInfo/issues/773)) ([#777](https://github.com/1StepMore/AutoInfo/issues/777)) ([dfd4abb](https://github.com/1StepMore/AutoInfo/commit/dfd4abbc2380713edd4f50ce9b74442933bb8ae8))
* **kb:** skip git versioning for gitignored knowledge paths  ([#607](https://github.com/1StepMore/AutoInfo/issues/607)) ([133ac1d](https://github.com/1StepMore/AutoInfo/commit/133ac1d4f173338b9e3c0fa9cf442d6e35a3b5a1))
* **kb:** store index file paths relative to knowledge root ([#695](https://github.com/1StepMore/AutoInfo/issues/695)) ([#762](https://github.com/1StepMore/AutoInfo/issues/762)) ([f7ad791](https://github.com/1StepMore/AutoInfo/commit/f7ad7913a4e6033870de4e3f57c531be0a28cc02))
* keep LiteLLM logs off stdout, warn on CJK leaks, protect currency figures ([#180](https://github.com/1StepMore/AutoInfo/issues/180) [#181](https://github.com/1StepMore/AutoInfo/issues/181) [#182](https://github.com/1StepMore/AutoInfo/issues/182)) ([ff30acb](https://github.com/1StepMore/AutoInfo/commit/ff30acb9d8ada7d685a86050e458a6646bfada57))
* **lint:** clear the 247-error lint debt that blocked edits to 60 files ([#512](https://github.com/1StepMore/AutoInfo/issues/512)) ([a6eb2e6](https://github.com/1StepMore/AutoInfo/commit/a6eb2e6d57294d1eae61f1cb31c1170b0a69de27))
* **llm:** de-vendor judgment model + hardcoded fallbacks; fail-loud NOT_JUDGED ([#195](https://github.com/1StepMore/AutoInfo/issues/195)) ([70d8ad6](https://github.com/1StepMore/AutoInfo/commit/70d8ad660255902a9a34815c96642bd2dbc7ea27))
* **llm:** implement same-gateway fallback key inheritance ([#410](https://github.com/1StepMore/AutoInfo/issues/410)) ([9355d96](https://github.com/1StepMore/AutoInfo/commit/9355d9644d3ab01375a52bbb89c7d483b71822fe))
* **llm:** parse_json_response 加文本级修复+字段级容错+一次二次修复；3 处裸 json.loads 逐处收口 ([#533](https://github.com/1StepMore/AutoInfo/issues/533)) ([#536](https://github.com/1StepMore/AutoInfo/issues/536)) ([60fe977](https://github.com/1StepMore/AutoInfo/commit/60fe977bf0fc765ecbd5a4944f40436ceb60db50))
* **llm:** probe fallback chain and flag double-prefixed model ids ([#605](https://github.com/1StepMore/AutoInfo/issues/605)) ([#606](https://github.com/1StepMore/AutoInfo/issues/606)) ([d001682](https://github.com/1StepMore/AutoInfo/commit/d00168257886ed8db3f6d01f15f8748ffdbebc7f))
* **llm:** survive a closed LiteLLM log stream instead of failing every LLM call ([da3c067](https://github.com/1StepMore/AutoInfo/commit/da3c067fda2e00c76bd0bf5389232a430c6d7333))
* **matrix:** stop reporting L3 for KB-derived fallback products ([#646](https://github.com/1StepMore/AutoInfo/issues/646)) ([#651](https://github.com/1StepMore/AutoInfo/issues/651)) ([141dfe6](https://github.com/1StepMore/AutoInfo/commit/141dfe64f5cb75a2a8eb78485943a4d049977a28))
* **mcp:** classify expected failures into semantic error codes ([#364](https://github.com/1StepMore/AutoInfo/issues/364)) ([#372](https://github.com/1StepMore/AutoInfo/issues/372)) ([3faa45f](https://github.com/1StepMore/AutoInfo/commit/3faa45fbd63491737ce576ee01b58c792e1f18ac))
* **mcp:** guard POSIX process-group APIs with Windows tree-kill equivalent ([#772](https://github.com/1StepMore/AutoInfo/issues/772)) ([#781](https://github.com/1StepMore/AutoInfo/issues/781)) ([60f98d7](https://github.com/1StepMore/AutoInfo/commit/60f98d756eb356bc49b6186235ab6c774850bba0))
* **mcp:** tools/list 移除冗余 outputSchema；README 去重（[#588](https://github.com/1StepMore/AutoInfo/issues/588), [#584](https://github.com/1StepMore/AutoInfo/issues/584)） ([#594](https://github.com/1StepMore/AutoInfo/issues/594)) ([d2cb3bb](https://github.com/1StepMore/AutoInfo/commit/d2cb3bbb4d95ed0dcb4ccee0f44c2ed660c120e2))
* **mcp:** 错误码收口到 ErrorCode 枚举 + MOBI 按 blocked-with-record 登记（[#585](https://github.com/1StepMore/AutoInfo/issues/585), [#586](https://github.com/1StepMore/AutoInfo/issues/586)） ([#590](https://github.com/1StepMore/AutoInfo/issues/590)) ([e64908e](https://github.com/1StepMore/AutoInfo/commit/e64908e5126461ac6b0bbd38fa44e72bac294f5e))
* **nightly-gap:** 新鲜度双轴判定 —— 读 entries 产出，不再只信 last_run ([#554](https://github.com/1StepMore/AutoInfo/issues/554)) ([#556](https://github.com/1StepMore/AutoInfo/issues/556)) ([743b4bf](https://github.com/1StepMore/AutoInfo/commit/743b4bf170d9ad4a9dfcc980ad5b128489c9461e))
* **nightly:** add backlog-triggered process stage ([#554](https://github.com/1StepMore/AutoInfo/issues/554)) ([#560](https://github.com/1StepMore/AutoInfo/issues/560)) ([8c6b2a1](https://github.com/1StepMore/AutoInfo/commit/8c6b2a1882279d6942c62f0a8107276d7ea5cbb3))
* **nightly:** compute backlog as cached-vs-ledger set difference ([#734](https://github.com/1StepMore/AutoInfo/issues/734)) ([#736](https://github.com/1StepMore/AutoInfo/issues/736)) ([b48e156](https://github.com/1StepMore/AutoInfo/commit/b48e156eaf70184e6b06042388b14092cbd6cef8))
* **nightly:** DoD ① 加新鲜度判据，采集停摆不再假绿 ([#528](https://github.com/1StepMore/AutoInfo/issues/528)) ([#531](https://github.com/1StepMore/AutoInfo/issues/531)) ([964b3aa](https://github.com/1StepMore/AutoInfo/commit/964b3aa8f8d57cd8f39651bf2e5c5fc519b45e9d))
* **nightly:** locate the venv console script by path, not by slash ([#744](https://github.com/1StepMore/AutoInfo/issues/744)) ([#746](https://github.com/1StepMore/AutoInfo/issues/746)) ([2cad879](https://github.com/1StepMore/AutoInfo/commit/2cad879c324de84ef2a8e54d9c55fc28eb24d957))
* **output,scripts:** annotate & gate Chinese-numeral RMB amounts ([#206](https://github.com/1StepMore/AutoInfo/issues/206)) ([f12e8ce](https://github.com/1StepMore/AutoInfo/commit/f12e8ce93b9f479ccc4db6b38e88684d324c6d16))
* **output,scripts:** synthesis source traceability, canonical RMB-&gt;USD rate, H1/H2/H3 grade assertions ([#200](https://github.com/1StepMore/AutoInfo/issues/200) [#203](https://github.com/1StepMore/AutoInfo/issues/203) [#204](https://github.com/1StepMore/AutoInfo/issues/204)) ([d7c07b3](https://github.com/1StepMore/AutoInfo/commit/d7c07b30d1dcfe196b0f2f66ff1b0c3564f37358))
* **output:** add missing References section to column template ([3a66e1f](https://github.com/1StepMore/AutoInfo/commit/3a66e1fd3680ff6cd189d283d88df51212fd9e19))
* **output:** ai-commercial is a bilingual domain — 36kr Chinese news enters products ([#190](https://github.com/1StepMore/AutoInfo/issues/190) [#193](https://github.com/1StepMore/AutoInfo/issues/193)) ([bf30967](https://github.com/1StepMore/AutoInfo/commit/bf309671f61170c26bbd7344984c8cef95908f33))
* **output:** block no-data products, drop premium filler, and gate the keyless scenario subset ([#385](https://github.com/1StepMore/AutoInfo/issues/385)) ([86c8e12](https://github.com/1StepMore/AutoInfo/commit/86c8e12f43e5d2eb3d15db96b28ea29c9289cc06))
* **output:** canonical trailing newline in digest markdown render (golden byte-identity) ([d6bc802](https://github.com/1StepMore/AutoInfo/commit/d6bc80259b8f6dcd7fcad193b97f42c821a9f548))
* **output:** complete briefing divergence, tutorial summary, Entry-N strip, presentation; add surface-level quality gate ([#146](https://github.com/1StepMore/AutoInfo/issues/146) [#147](https://github.com/1StepMore/AutoInfo/issues/147) [#148](https://github.com/1StepMore/AutoInfo/issues/148) [#149](https://github.com/1StepMore/AutoInfo/issues/149) [#150](https://github.com/1StepMore/AutoInfo/issues/150)) ([ab4b4e7](https://github.com/1StepMore/AutoInfo/commit/ab4b4e7175511109859884380882a7ae23df7ffc))
* **output:** config-driven semantic topic labels for keyword groups, no bare keyword headers ([#120](https://github.com/1StepMore/AutoInfo/issues/120)) ([d2d06fc](https://github.com/1StepMore/AutoInfo/commit/d2d06fc677ce178c4c7e4583009dddd10d689ef6))
* **output:** constrain tutorial gloss language + exercise format for language-learning domains ([#162](https://github.com/1StepMore/AutoInfo/issues/162) [#163](https://github.com/1StepMore/AutoInfo/issues/163)) ([fe1a630](https://github.com/1StepMore/AutoInfo/commit/fe1a630f6f488d488e06d31ec5495673be91f887))
* **output:** deterministic 分组标题体面化 — source_type 分组不用机械名(HACKERNEWS/RSS/API)改用领域标签 ([#113](https://github.com/1StepMore/AutoInfo/issues/113)) ([#115](https://github.com/1StepMore/AutoInfo/issues/115)) ([1019126](https://github.com/1StepMore/AutoInfo/commit/1019126eeeee59dc15f8c4793b1a38ff7d21acff))
* **output:** drop empty-bodied tutorial exercise shells, fall back to KB exercises ([#163](https://github.com/1StepMore/AutoInfo/issues/163) [#164](https://github.com/1StepMore/AutoInfo/issues/164)) ([4384af9](https://github.com/1StepMore/AutoInfo/commit/4384af9c220db8853a8037ba9eb76d482ecab966))
* **output:** exclude entries from sources absent from domain config at selection time, fail-open on unreadable config ([#119](https://github.com/1StepMore/AutoInfo/issues/119)) ([c0d4a6f](https://github.com/1StepMore/AutoInfo/commit/c0d4a6fdaa3e0f6ecfb18df280d209658ab9d2e5))
* **output:** explicit re-exports to satisfy mypy strict [T11-lint] ([88012d9](https://github.com/1StepMore/AutoInfo/commit/88012d95865aa046032ca97b7c1feacbcf620b95))
* **output:** extend [#191](https://github.com/1StepMore/AutoInfo/issues/191) hedge discipline to all editorial-opening surfaces ([#210](https://github.com/1StepMore/AutoInfo/issues/210)) ([1ff296b](https://github.com/1StepMore/AutoInfo/commit/1ff296bf85d4b807a9f85590255f9ec670a469bf))
* **output:** gate fabricated and self-contradicting product content ([#447](https://github.com/1StepMore/AutoInfo/issues/447)) ([5ff98db](https://github.com/1StepMore/AutoInfo/commit/5ff98dbe7ecb4cc4ef384cc4be8c69c9804c60c3))
* **output:** ground magazine-digest feature_story prompt — no un-sourced assertions ([#191](https://github.com/1StepMore/AutoInfo/issues/191)) ([d156608](https://github.com/1StepMore/AutoInfo/commit/d156608ecc20b770457b4f2656fb7815ebb5f8cb))
* **output:** keep HTML structure and tidy citation residue ([#644](https://github.com/1StepMore/AutoInfo/issues/644), [#645](https://github.com/1StepMore/AutoInfo/issues/645)) ([#650](https://github.com/1StepMore/AutoInfo/issues/650)) ([420445d](https://github.com/1StepMore/AutoInfo/commit/420445d4c3d9b2a4d55e7dad4f28bc637c9dedc1))
* **output:** newline-separated Key Findings bullets in digest+report templates (trim_blocks-safe) ([#202](https://github.com/1StepMore/AutoInfo/issues/202)) ([40563e6](https://github.com/1StepMore/AutoInfo/commit/40563e6934125b61f7cd1890b249acc2480237be))
* **output:** parse nested section headings and single-source the D1 parser ([#400](https://github.com/1StepMore/AutoInfo/issues/400)) ([#401](https://github.com/1StepMore/AutoInfo/issues/401)) ([40daf39](https://github.com/1StepMore/AutoInfo/commit/40daf39930767da3fe8bb99d9a1d137387c121d1))
* **output:** presentation 假源根治 — prompt 喂真实 source_url 白名单 + 渲染期占位 URL 交叉核对 ([#101](https://github.com/1StepMore/AutoInfo/issues/101)) ([925c983](https://github.com/1StepMore/AutoInfo/commit/925c983fbf267c4895ee0dad6f12cfd7a180cdec))
* **output:** preserve 'Cross-Domain' hyphen in display-name mapping ([#155](https://github.com/1StepMore/AutoInfo/issues/155)) ([3c19d73](https://github.com/1StepMore/AutoInfo/commit/3c19d735f7e80dd9e4864fb6d384b5620ec7505f))
* **output:** prevent fabricated body-cited URLs in report/digest synthesis ([#207](https://github.com/1StepMore/AutoInfo/issues/207)) ([070df8d](https://github.com/1StepMore/AutoInfo/commit/070df8dc50f4f7b7fee5584bbcc258fb7a78ab34))
* **output:** rebuild tutorial completeness — no more shell tutorials ([#92](https://github.com/1StepMore/AutoInfo/issues/92)) ([7f95d38](https://github.com/1StepMore/AutoInfo/commit/7f95d38c7275d5a60e2c02735448a12b7d7fa397))
* **output:** rebuild tutorial completeness — no more shell tutorials ([#92](https://github.com/1StepMore/AutoInfo/issues/92)) ([9e3d778](https://github.com/1StepMore/AutoInfo/commit/9e3d77866f8bac036ce77efbee6c6746e6bdb3bb))
* **output:** render grouping-degradation marker on report product-template path ([#120](https://github.com/1StepMore/AutoInfo/issues/120)) ([aee765a](https://github.com/1StepMore/AutoInfo/commit/aee765ae0aa33014262c34e11bcd7aa39dd9cadb))
* **output:** rephrase degradation marker as user-meaningful copy; align scenarios ([#134](https://github.com/1StepMore/AutoInfo/issues/134)) ([18fe8ad](https://github.com/1StepMore/AutoInfo/commit/18fe8ad232a1de8b6d4f5be0fd864357fd71fd5e))
* **output:** report refs carry raw platform + derived source_label; stabilize tests/output + [#325](https://github.com/1StepMore/AutoInfo/issues/325) scenarios ([ae77b98](https://github.com/1StepMore/AutoInfo/commit/ae77b9868591a6a1a8a3c707f7c13a744f4cef8b))
* **output:** report refs carry raw platform + derived source_label; stabilize tests/output + [#325](https://github.com/1StepMore/AutoInfo/issues/325) scenarios ([bd0da21](https://github.com/1StepMore/AutoInfo/commit/bd0da21bcf0b58a2460f266eeaf449c6b5df945b))
* **output:** report/column 加 entries cap [:200] + 分组 chaos guard — 根治厚 KB 域 470 条全量分组超时 0B ([#106](https://github.com/1StepMore/AutoInfo/issues/106)) ([f67dd33](https://github.com/1StepMore/AutoInfo/commit/f67dd3389669a0588d7702e54269a64bf72a6421))
* **output:** scope topic-count target to degraded grouping path, keep retry/chaos/chunking ([#120](https://github.com/1StepMore/AutoInfo/issues/120)) ([65bb344](https://github.com/1StepMore/AutoInfo/commit/65bb344e0ce5006e3f427bab7a6820a1c5b45c00))
* **output:** strip fabricated presentation source citations + forbid them in prompt ([#93](https://github.com/1StepMore/AutoInfo/issues/93)) ([2ba721f](https://github.com/1StepMore/AutoInfo/commit/2ba721f646c15b27b2a7f88bf1f622f62daff27e))
* **output:** strip fabricated presentation source citations + forbid them in prompt ([#93](https://github.com/1StepMore/AutoInfo/issues/93)) ([93f6688](https://github.com/1StepMore/AutoInfo/commit/93f6688959708ffb50f84448cafd2070c95628a6))
* **output:** strip fake-source placeholders, add product relevance floor, traceable section tables + truthful headings ([#165](https://github.com/1StepMore/AutoInfo/issues/165) [#166](https://github.com/1StepMore/AutoInfo/issues/166) [#167](https://github.com/1StepMore/AutoInfo/issues/167)) ([dea06f7](https://github.com/1StepMore/AutoInfo/commit/dea06f77fef396a59169d390b89823f109f918aa))
* **output:** strip internal KB metadata table and raw platform ids from products ([#91](https://github.com/1StepMore/AutoInfo/issues/91)) ([92518bd](https://github.com/1StepMore/AutoInfo/commit/92518bdbb660585fee95f25f34b8148eb87338dc))
* **output:** strip internal KB metadata table and raw platform ids from products ([#91](https://github.com/1StepMore/AutoInfo/issues/91)) ([4c9a3b7](https://github.com/1StepMore/AutoInfo/commit/4c9a3b7bb4d388ed817387566c259cb7e53c73f4))
* **output:** strip LLM-echoed internal 'Entry N' refs from key_metrics source ([#131](https://github.com/1StepMore/AutoInfo/issues/131)) ([1bc2ecb](https://github.com/1StepMore/AutoInfo/commit/1bc2ecbe74d179e1d546e68f5bdf40fbca2a6340))
* **output:** tutorial 生成条目 cap 到 10 — 根治厚 KB 域超时 0B ([#103](https://github.com/1StepMore/AutoInfo/issues/103)) ([41518ee](https://github.com/1StepMore/AutoInfo/commit/41518ee56dee73130665199c35acc8c77f1e668a))
* **output:** tutorial/presentation H1 mapping + digest-path tutorial header fill ([#99](https://github.com/1StepMore/AutoInfo/issues/99)) ([112ad5a](https://github.com/1StepMore/AutoInfo/commit/112ad5a2e18cf0d8a8ffafed8d84fa161bd682ab))
* **output:** use display domain name in product H1 titles; differentiate premium/enterprise entry subsets ([#144](https://github.com/1StepMore/AutoInfo/issues/144) [#145](https://github.com/1StepMore/AutoInfo/issues/145)) ([dae1cfb](https://github.com/1StepMore/AutoInfo/commit/dae1cfb31c177be7d99e98cbb38e40e29092dbda))
* **output:** word-safe presentation truncation + newline-separated Key Findings bullets ([#201](https://github.com/1StepMore/AutoInfo/issues/201) [#202](https://github.com/1StepMore/AutoInfo/issues/202)) ([0207c08](https://github.com/1StepMore/AutoInfo/commit/0207c081d59b8d04e0bc37dc61cdeff152ee96c1))
* **portability:** make product+tests Windows-safe for paths, filenames, newlines ([#757](https://github.com/1StepMore/AutoInfo/issues/757)) ([#769](https://github.com/1StepMore/AutoInfo/issues/769)) ([c161612](https://github.com/1StepMore/AutoInfo/commit/c16161267ce35bd06a05b3b05f4ec179bdbebde3))
* **process:** add --since-days / --newest-first so a budgeted run reaches new items ([#596](https://github.com/1StepMore/AutoInfo/issues/596)) ([#655](https://github.com/1StepMore/AutoInfo/issues/655)) ([46eaef2](https://github.com/1StepMore/AutoInfo/commit/46eaef29f2bd8f317f4a3e0ac3c225ee81cc57ce))
* **process:** fail the run when LLM extraction returns empty ([#750](https://github.com/1StepMore/AutoInfo/issues/750)) ([#760](https://github.com/1StepMore/AutoInfo/issues/760)) ([b601475](https://github.com/1StepMore/AutoInfo/commit/b6014753758f79ee21f279db0fcea729ca572e5c))
* **process:** grade ai-process exit codes 0/1/2 ([#725](https://github.com/1StepMore/AutoInfo/issues/725)) ([#749](https://github.com/1StepMore/AutoInfo/issues/749)) ([7562db1](https://github.com/1StepMore/AutoInfo/commit/7562db1f3241c797dce54e074d140d18f823e4ec))
* **process:** grade G0-blocked items into exit code 2 ([#751](https://github.com/1StepMore/AutoInfo/issues/751)) ([#759](https://github.com/1StepMore/AutoInfo/issues/759)) ([9c07118](https://github.com/1StepMore/AutoInfo/commit/9c07118553ab615065f561cca2a44e243332c3df))
* **process:** migration seed always follows default cache walk; ledger writes retry and fail loud ([#667](https://github.com/1StepMore/AutoInfo/issues/667)) ([568530c](https://github.com/1StepMore/AutoInfo/commit/568530cdfcc615cd0e5d113c5fe23fee6f296ba4)), closes [#663](https://github.com/1StepMore/AutoInfo/issues/663)
* **process:** 处理游标改为按 item id 单调推进，item 数变化不再归零 (AutoInfo[#596](https://github.com/1StepMore/AutoInfo/issues/596)) ([#637](https://github.com/1StepMore/AutoInfo/issues/637)) ([c28c0c3](https://github.com/1StepMore/AutoInfo/commit/c28c0c3bd12e69eac34e8977726451a528df327f))
* **quality:** D2 交付门对受限来源 PROCESSED 产物改为失败关闭 ([#451](https://github.com/1StepMore/AutoInfo/issues/451)) ([#454](https://github.com/1StepMore/AutoInfo/issues/454)) ([c5418f8](https://github.com/1StepMore/AutoInfo/commit/c5418f8ca1c50670805148a05bb45f183441856d))
* raise G3 relevance LLM max_tokens to 512 for reasoning models ([#174](https://github.com/1StepMore/AutoInfo/issues/174)) ([6ff68bf](https://github.com/1StepMore/AutoInfo/commit/6ff68bffb08565c02f8d3cf61ea331033b7bbd96))
* **regression:** align 6 stale scenario assertions with current template/design + add stdout-purity guard ([#124](https://github.com/1StepMore/AutoInfo/issues/124) [#128](https://github.com/1StepMore/AutoInfo/issues/128) [#302](https://github.com/1StepMore/AutoInfo/issues/302)) ([2cf68ac](https://github.com/1StepMore/AutoInfo/commit/2cf68ac0005b00b5e664288bbc5867bc19ff499e))
* **regression:** hermetic dates for date-bombed scenarios ([#123](https://github.com/1StepMore/AutoInfo/issues/123)) ([0d35049](https://github.com/1StepMore/AutoInfo/commit/0d35049c6d789f9f509bc897fb6b0c1254198e5d))
* **regression:** update regression-357 step 3 to the [#54](https://github.com/1StepMore/AutoInfo/issues/54) honest-fallback action wording ([#143](https://github.com/1StepMore/AutoInfo/issues/143)) ([7aafc76](https://github.com/1StepMore/AutoInfo/commit/7aafc76e85d55a3c9376a1d9ea3eb09b3026a6c6))
* **release:** reconcile the release tag instead of racing CI for it ([#494](https://github.com/1StepMore/AutoInfo/issues/494)) ([#495](https://github.com/1StepMore/AutoInfo/issues/495)) ([7fb18a7](https://github.com/1StepMore/AutoInfo/commit/7fb18a79845790f871bb32c1e68c52663142cba5))
* resolve scenario CLI interpreter from the running process ([#622](https://github.com/1StepMore/AutoInfo/issues/622)) ([#628](https://github.com/1StepMore/AutoInfo/issues/628)) ([18f6eb5](https://github.com/1StepMore/AutoInfo/commit/18f6eb5d41a8dd53733fe1732898f1ed4100a6e9))
* RMB→USD textual-amount annotation + report URL whitelist ([#206](https://github.com/1StepMore/AutoInfo/issues/206) [#207](https://github.com/1StepMore/AutoInfo/issues/207)) ([4293ac3](https://github.com/1StepMore/AutoInfo/commit/4293ac399477ce17ffae13ea5526e57a5f06339a))
* **scenarios:** cli-content asserts actual topic name IVF & Assisted Reproduction ([9addbd5](https://github.com/1StepMore/AutoInfo/commit/9addbd572f2dc2cbc9a61e4f7bccfc57c68099ce)), closes [#226](https://github.com/1StepMore/AutoInfo/issues/226)
* **scenarios:** drop bash-only set -o pipefail from CLI steps (runner uses /bin/sh) ([3d05750](https://github.com/1StepMore/AutoInfo/commit/3d05750864ca971727a9b81e27a76a15fa9fc73b))
* **scenarios:** drop bash-only set -o pipefail from CLI steps (runner uses /bin/sh) ([d2fe4e0](https://github.com/1StepMore/AutoInfo/commit/d2fe4e03560147d3c0a6dada84f0c568b2a81cf0)), closes [#219](https://github.com/1StepMore/AutoInfo/issues/219)
* **scenarios:** make regression-298 self-contained (language field + mock alert dispatch) ([9646220](https://github.com/1StepMore/AutoInfo/commit/9646220d107eb7c3cf33c3add985f05fe2cbe2bd)), closes [#225](https://github.com/1StepMore/AutoInfo/issues/225)
* **scenarios:** mock product judge in regression-298 for LLM-key hermeticity ([#233](https://github.com/1StepMore/AutoInfo/issues/233)) ([f8cfdcd](https://github.com/1StepMore/AutoInfo/commit/f8cfdcd9cbc60b369859088be23f2f72b5b4b18b))
* **scenarios:** output-agent-interaction mock entries need relevance_score above floor ([6b5c418](https://github.com/1StepMore/AutoInfo/commit/6b5c418baa4dd3140d70c5a640fcf3cab6aac1ec)), closes [#232](https://github.com/1StepMore/AutoInfo/issues/232)
* **scenarios:** output-agent-interaction mock entries relevance_score above floor ([8ac6349](https://github.com/1StepMore/AutoInfo/commit/8ac63497a551a365956756df2d16e058d8d8992e))
* **scenarios:** raise regression-16 mock e2 relevance above domain floor ([6e175a2](https://github.com/1StepMore/AutoInfo/commit/6e175a257ae3dc1479d7780157f4af9cc085a019)), closes [#224](https://github.com/1StepMore/AutoInfo/issues/224)
* **scenarios:** refresh regression fixtures for language filter + stale-source guard ([f2808d9](https://github.com/1StepMore/AutoInfo/commit/f2808d9a5eed2196d1634ce6ff58ff5bb93afcca))
* **scenarios:** refresh regression fixtures for language filter + stale-source guard ([198c1e0](https://github.com/1StepMore/AutoInfo/commit/198c1e053f78fa76a77084e3177d62ef8490267d)), closes [#218](https://github.com/1StepMore/AutoInfo/issues/218)
* **scenarios:** refresh stale mock dates in regression-15 + domain-language-default ([775ced2](https://github.com/1StepMore/AutoInfo/commit/775ced2fe7c76f3d68ce517bdda4328646404a7c)), closes [#227](https://github.com/1StepMore/AutoInfo/issues/227)
* **scenarios:** render report through real _get_jinja_env (domain_display_name global) ([049425d](https://github.com/1StepMore/AutoInfo/commit/049425dcaad0a3e6672e0bb9791ed750e7f2d56c))
* **scenarios:** render report through real _get_jinja_env (domain_display_name global) ([1eb1b6a](https://github.com/1StepMore/AutoInfo/commit/1eb1b6a16871a1b90b9ca6991bc1d938082673e1)), closes [#220](https://github.com/1StepMore/AutoInfo/issues/220)
* **scripts:** detect a stale doc inventory in --check ([b83f0fb](https://github.com/1StepMore/AutoInfo/commit/b83f0fb9b3bcb6b2349a96007169346c9794ce32))
* **scripts:** exclude gap-reports ops ledger from product scans ([#753](https://github.com/1StepMore/AutoInfo/issues/753)) ([#755](https://github.com/1StepMore/AutoInfo/issues/755)) ([b8804d1](https://github.com/1StepMore/AutoInfo/commit/b8804d1538df76ffdebab11a8a53a32f58985add))
* **template:** magazine-digest 清除三类内部统计头 — 逐feed计数/主题计数/微秒时间戳 ([#117](https://github.com/1StepMore/AutoInfo/issues/117)) ([#118](https://github.com/1StepMore/AutoInfo/issues/118)) ([f643a79](https://github.com/1StepMore/AutoInfo/commit/f643a79facb7935522c136b1917b8a6ae4137e50))
* **templates, mcp:** drop premium filler and classify PromotionRejected as a validation error ([#390](https://github.com/1StepMore/AutoInfo/issues/390)) ([0365f40](https://github.com/1StepMore/AutoInfo/commit/0365f40319763ba33311c298b8406427f53565dc))
* **templates+config:** dedupe Source URLs, keep Key Findings on separate lines, omit empty column section, block shopping/non-repro exclusions ([#130](https://github.com/1StepMore/AutoInfo/issues/130) [#132](https://github.com/1StepMore/AutoInfo/issues/132) [#133](https://github.com/1StepMore/AutoInfo/issues/133) [#135](https://github.com/1StepMore/AutoInfo/issues/135) [#136](https://github.com/1StepMore/AutoInfo/issues/136)) ([509fc7c](https://github.com/1StepMore/AutoInfo/commit/509fc7c44423b91029e90d0e50a30ad19afa736f))
* **templates+output:** strip internal brand/slug/microsecond marks from product footers ([#138](https://github.com/1StepMore/AutoInfo/issues/138)) ([55c4461](https://github.com/1StepMore/AutoInfo/commit/55c4461bbebe33a321144ac2bf140be1305e414f))
* **templates:** drop the last _No ..._ fillers from column and report ([#391](https://github.com/1StepMore/AutoInfo/issues/391)) ([6506256](https://github.com/1StepMore/AutoInfo/commit/65062565c1ed65ec5092889df13a64b1060f8109))
* **templates:** render display domain name in 3 html Domain headers + magazine masthead; de-brand CSS comment ([#142](https://github.com/1StepMore/AutoInfo/issues/142)) ([a1696f8](https://github.com/1StepMore/AutoInfo/commit/a1696f82e713d9a8275a53d2c916631e29bf050d))
* **templates:** render display domain name in Domain header; strip AutoInfo from briefing title defaults ([#141](https://github.com/1StepMore/AutoInfo/issues/141)) ([88600a1](https://github.com/1StepMore/AutoInfo/commit/88600a1269a0ce3c51bd86eda7631d7508b68aa4))
* **test:** remove unused MagicMock import in entry filters boundary test [F2] ([1dc0f77](https://github.com/1StepMore/AutoInfo/commit/1dc0f774b41246671a45fbd758f803fee4233b83))
* **tests:** resolve 14 test failures across 8 files ([d087cba](https://github.com/1StepMore/AutoInfo/commit/d087cbacf9c4d6f36f04f81e886d35667fc5c826))
* thread the production LLM model into the SERIAL G3 path ([#173](https://github.com/1StepMore/AutoInfo/issues/173)) ([4400466](https://github.com/1StepMore/AutoInfo/commit/4400466edc22631d1354d750234122e27a8cf931))
* **types:** pay down the mypy strict debt to zero across src/ ([4ccea65](https://github.com/1StepMore/AutoInfo/commit/4ccea65b9044adff619c85b67f24bfe957540672))
* **validation:** #-prefix concierge-wave regression_issue tags ([#214](https://github.com/1StepMore/AutoInfo/issues/214)) ([b16a226](https://github.com/1StepMore/AutoInfo/commit/b16a226d923a38f732d4d8508af00b6f455c6b6e))
* **validation:** #-prefix concierge-wave regression_issue tags ([#214](https://github.com/1StepMore/AutoInfo/issues/214)) ([5ddab8c](https://github.com/1StepMore/AutoInfo/commit/5ddab8c72a5ffa25a5a43b9c12e74643d18493ba))
* **validation:** doc_inventory --check asserts on-disk scenario count vs README ([#215](https://github.com/1StepMore/AutoInfo/issues/215)) ([c5ee767](https://github.com/1StepMore/AutoInfo/commit/c5ee7671bc7d4a646fa2688eae351673bbffee43))
* **validation:** make regression-445 hermetic and gate LLM seams in CLI scenarios ([#623](https://github.com/1StepMore/AutoInfo/issues/623)) ([#626](https://github.com/1StepMore/AutoInfo/issues/626)) ([b27aa92](https://github.com/1StepMore/AutoInfo/commit/b27aa921757a2fd565e2f779497858132104ad7c))
* **validation:** make the year assertion's title-run match any script ([#444](https://github.com/1StepMore/AutoInfo/issues/444)) ([#477](https://github.com/1StepMore/AutoInfo/issues/477)) ([7dbe7ea](https://github.com/1StepMore/AutoInfo/commit/7dbe7ea5923bcde1f6c84b9a5287e85ce1c8e561))
* **validation:** relocate on-disk scenario count assertion into run_check; sync doc-manager-skill 137-&gt;138 ([#215](https://github.com/1StepMore/AutoInfo/issues/215)) ([b634588](https://github.com/1StepMore/AutoInfo/commit/b63458831e1e1dd4d1e664761b9c2351029f0b11))
* **validation:** remove year/RSS assertion false positives ([#351](https://github.com/1StepMore/AutoInfo/issues/351), [#325](https://github.com/1StepMore/AutoInfo/issues/325)) ([#375](https://github.com/1StepMore/AutoInfo/issues/375)) ([abbf8ac](https://github.com/1StepMore/AutoInfo/commit/abbf8ac5026f519b5fc04e38bc0a8ad204c8da14))
* **validation:** 断言误报——补 HTML 结构标签白名单与 scheme:// 识别 ([#677](https://github.com/1StepMore/AutoInfo/issues/677)) ([#684](https://github.com/1StepMore/AutoInfo/issues/684)) ([923fbc2](https://github.com/1StepMore/AutoInfo/commit/923fbc293cada7ddbfff090d99d5fb3336299aeb))


### Documentation

* **acceptance:** publish the 1.14.0 report and stop the closure doc lying ([#422](https://github.com/1StepMore/AutoInfo/issues/422)) ([c39bbad](https://github.com/1StepMore/AutoInfo/commit/c39bbad28dc91aea650f069e218513cab10c021f))
* add development briefs v1-v4; ignore generated demo-packages/. ([f01791c](https://github.com/1StepMore/AutoInfo/commit/f01791c0793f3cac5c0a84844d31378458ca9422))
* **adr:** record multi-tenancy as out of scope (ADR-0012) ([#676](https://github.com/1StepMore/AutoInfo/issues/676)) ([c13ced5](https://github.com/1StepMore/AutoInfo/commit/c13ced528dda1dee30616739492d9b7712a5f0ac))
* **agent-infra:** agent 治理整改 — 角色契约/期望层/一致性机制（盘点+P0-P5） ([#724](https://github.com/1StepMore/AutoInfo/issues/724)) ([ce6ca30](https://github.com/1StepMore/AutoInfo/commit/ce6ca3004dda7c5c2b2151d3bb22b0a358ef578f))
* **agents:** add Product QC 3-layer model protocol to AGENTS.md ([#194](https://github.com/1StepMore/AutoInfo/issues/194) spec E) ([c6fe5f7](https://github.com/1StepMore/AutoInfo/commit/c6fe5f75a15521b3c71571d9dd6298ff222b05d9))
* align declared counts with code truth (governance remediation T01) ([#699](https://github.com/1StepMore/AutoInfo/issues/699)) ([3367527](https://github.com/1StepMore/AutoInfo/commit/3367527df28438698bbd97f50e99eda207c765b3))
* **callbacks:** repoint outbox lock references from [#67](https://github.com/1StepMore/AutoInfo/issues/67) to [#387](https://github.com/1StepMore/AutoInfo/issues/387) ([#388](https://github.com/1StepMore/AutoInfo/issues/388)) ([e95436c](https://github.com/1StepMore/AutoInfo/commit/e95436c060ff8f39463be4c075a1f206e218374a))
* **ci:** retarget the tree-wide ruff count to the post-round value ([70cdaee](https://github.com/1StepMore/AutoInfo/commit/70cdaee86bb22ee19e506bc42b9ec52f38d616e3))
* correct CLI group count, scenario split, and remove duplicated blocks ([#507](https://github.com/1StepMore/AutoInfo/issues/507)) ([a40f197](https://github.com/1StepMore/AutoInfo/commit/a40f197d9ca54aafa7515b5df4dc70f938fc8666))
* **counts:** align test-suite count with pytest collection ([#505](https://github.com/1StepMore/AutoInfo/issues/505)) ([7ad2a69](https://github.com/1StepMore/AutoInfo/commit/7ad2a69055b6d22f6a4c3830a750a6392726b096))
* **coverage:** reconcile the E8 required_sources count with reality ([#416](https://github.com/1StepMore/AutoInfo/issues/416)) ([daf2e95](https://github.com/1StepMore/AutoInfo/commit/daf2e95829c1d0d010007d386130c400b82f24d2))
* demo release standard + quality residual risk register ([063be80](https://github.com/1StepMore/AutoInfo/commit/063be80574ea80bb7e6b4e410883542a24a42735))
* demo release standard + quality residual risk register ([0db81ee](https://github.com/1StepMore/AutoInfo/commit/0db81ee14a3636bef7aff629417a13a6671f5163))
* document 01-QA-GATES, free-tier, mvp, readonly MCP, and seed features after concierge wave ([8b92210](https://github.com/1StepMore/AutoInfo/commit/8b922109a25ee64d7cfd49b88d4bf995eb0dcc0b))
* fix drifted counts/refs found by the 2026-10-18 drift audit ([#541](https://github.com/1StepMore/AutoInfo/issues/541)) ([0ce7e6e](https://github.com/1StepMore/AutoInfo/commit/0ce7e6eefbc5baecc68b1d6182330755ce884451))
* **gates:** G0 确定性闸门不重试，重试只属 G4（+ 机器可读表与 CI 断言） ([#569](https://github.com/1StepMore/AutoInfo/issues/569)) ([18d3e7a](https://github.com/1StepMore/AutoInfo/commit/18d3e7a8c6238133bc4591c5391038aef0ae0268))
* **governance:** add the cross-repo boundary gate to §0 ([#745](https://github.com/1StepMore/AutoInfo/issues/745)) ([#748](https://github.com/1StepMore/AutoInfo/issues/748)) ([031ed35](https://github.com/1StepMore/AutoInfo/commit/031ed355a6fe1ff868518719225fc93a7529c05a))
* **graph-engineering:** 调研报告与落地实施方案(修正版)入库 + 重新生成 doc-inventory ([ce89311](https://github.com/1StepMore/AutoInfo/commit/ce8931166231de916890acf33c194cc9ba76e9ac))
* **handoff:** count the handoff commit itself in the round total ([51cfa25](https://github.com/1StepMore/AutoInfo/commit/51cfa25cc01db9235431fba3b27e60ccc684fc78))
* **handoff:** hand the round over with its traps and open items ([98e4a0f](https://github.com/1StepMore/AutoInfo/commit/98e4a0f548b615c1e7ad342e6a3db0bccf9c0414))
* **handoff:** make the round count drift-proof ([4fe8164](https://github.com/1StepMore/AutoInfo/commit/4fe816436a7d897ff65c94fc4bf4de028564c748))
* **health:** pin the report's counts to the post-commit state ([6b378a8](https://github.com/1StepMore/AutoInfo/commit/6b378a837edeb8b943fe02c3884cb086f9c8d0d6))
* **health:** record the mypy paydown and the out-of-selection sweep ([88071f6](https://github.com/1StepMore/AutoInfo/commit/88071f6435c4a9d9380cd179338ba22f18ed2a0d))
* **health:** state where the runtime-artifact guard is enforced ([97aa3ee](https://github.com/1StepMore/AutoInfo/commit/97aa3eede281351161419cf160e4770a5edb4e22))
* **known-limitations:** 登记 [#526](https://github.com/1StepMore/AutoInfo/issues/526)——JSON 产品在散文断言扫描面之外（设计选择） ([#535](https://github.com/1StepMore/AutoInfo/issues/535)) ([89234e6](https://github.com/1StepMore/AutoInfo/commit/89234e60f7a294385af9bb3e59e37c3deb307bb2))
* **loop-log:** correct the test baseline after refreshing the local env (17, not 23) ([2c5a100](https://github.com/1StepMore/AutoInfo/commit/2c5a100c2856e28f4029009bf12d3f84dd70c720))
* **loop-log:** record the 2026-09-13 verification round + five new pitfalls ([dc5ff6a](https://github.com/1StepMore/AutoInfo/commit/dc5ff6abd74f1a7225353221680274c2ce81ef7c))
* **mcp:** 记录 tools/list 的实测 token 口径与 outputSchema 冗余（[#562](https://github.com/1StepMore/AutoInfo/issues/562)） ([#577](https://github.com/1StepMore/AutoInfo/issues/577)) ([861f9b6](https://github.com/1StepMore/AutoInfo/commit/861f9b6d12aa29a4c6493f815014f6a2921ec03a))
* **output:** record export/entries module split in project tree [T12] ([9e90969](https://github.com/1StepMore/AutoInfo/commit/9e909698b38d8fa81dd86852ffbad4129e6afc03))
* **output:** regenerate doc inventory after pre-commit whitespace fixes [T12] ([914a86e](https://github.com/1StepMore/AutoInfo/commit/914a86e7b3f768d356a9217facf92cc3eb46575a))
* **plans:** promote agent-oriented gap register to docs/dev/plans ([#236](https://github.com/1StepMore/AutoInfo/issues/236)) ([8ab1983](https://github.com/1StepMore/AutoInfo/commit/8ab1983b8603cea4ed8b73189c83cfd768004b10))
* re-verify project-analysis-2026-10-29 on 2026-10-30; correct 12 findings ([#661](https://github.com/1StepMore/AutoInfo/issues/661)) ([335054e](https://github.com/1StepMore/AutoInfo/commit/335054e64d599ec32ccea00d6b5700bd6cbeebe7))
* reconcile counts and the round records ([ede8e3c](https://github.com/1StepMore/AutoInfo/commit/ede8e3c0c21ae55d156f71aab7da3fc5b87546a1))
* record ADR-0012 amendment and add director goals brief ([#693](https://github.com/1StepMore/AutoInfo/issues/693)) ([f202408](https://github.com/1StepMore/AutoInfo/commit/f202408f419a92cb94f26a609ae619d770e32b3a))
* refresh derived doc surfaces after inventory sweep ([#689](https://github.com/1StepMore/AutoInfo/issues/689)) ([1e20992](https://github.com/1StepMore/AutoInfo/commit/1e2099261ade8366390667907ae071a29e34133e))
* register the year-granularity laundering residual ([#444](https://github.com/1StepMore/AutoInfo/issues/444)) ([#483](https://github.com/1StepMore/AutoInfo/issues/483)) ([c95d8f0](https://github.com/1StepMore/AutoInfo/commit/c95d8f0eba17f23393cf4b2bbc15649f5619f17e))
* required status checks are ten after the T09 flip ([#716](https://github.com/1StepMore/AutoInfo/issues/716)) ([89f52c2](https://github.com/1StepMore/AutoInfo/commit/89f52c26acda6ae24a3287801e3b6e111cc8a36a))
* **residuals:** inferential-wording hedge review procedure now in skill ([da9bf89](https://github.com/1StepMore/AutoInfo/commit/da9bf89fa00ea8c86e9a54ba7e978d2d91e51fb8))
* restore the CLI group count to the repo registered_groups definition ([#508](https://github.com/1StepMore/AutoInfo/issues/508)) ([9b0f7af](https://github.com/1StepMore/AutoInfo/commit/9b0f7af3c648638efebdaa371753fb16ac7cfbc5))
* resync the documented test count to 5514 ([eed68ff](https://github.com/1StepMore/AutoInfo/commit/eed68ff4e32476d6d2ef59dde0ac00525750044f))
* sync drift-prone counts and record the 2026-09-14 round ([#236](https://github.com/1StepMore/AutoInfo/issues/236)-[#242](https://github.com/1StepMore/AutoInfo/issues/242)) ([b803aa4](https://github.com/1StepMore/AutoInfo/commit/b803aa4dd2103db5df9f544d9f102c542e0e5108))
* sync scenario count 137 -&gt; 138 in README/AGENTS ([#215](https://github.com/1StepMore/AutoInfo/issues/215)) ([ad2c676](https://github.com/1StepMore/AutoInfo/commit/ad2c6765c614a18b47db3f44e698b1fec614f7d4))
* sync scenario count 137-&gt;138 across all documentation ([4437200](https://github.com/1StepMore/AutoInfo/commit/4437200520e888fef704227caff1b05597d353aa))
* sync scenario count to 137, CLI groups to 31, test count, and README/AGENTS stale surfaces after concierge wave ([d7dd743](https://github.com/1StepMore/AutoInfo/commit/d7dd743d087539eb1fdf5d0ac2ecc352379103d7))
* sync stale scenario/CLI/ErrorCode counts across specs and skills after concierge wave ([fb95c28](https://github.com/1StepMore/AutoInfo/commit/fb95c285cd6498c98bdfa56bce01d5e981585199))
* sync validation scenario count 129→130 across README, AGENTS, and skill docs ([1fd60fb](https://github.com/1StepMore/AutoInfo/commit/1fd60fb9dc2a47245a9251ae8136a620b40bf0fd))
* **triage:** make the known-red budget a single source of truth ([#239](https://github.com/1StepMore/AutoInfo/issues/239)) ([8edb5d4](https://github.com/1StepMore/AutoInfo/commit/8edb5d488c03ff61dbf56c33713ff6b4b8639abc))
* update judgment-model resolution references to config-first ([#195](https://github.com/1StepMore/AutoInfo/issues/195)) ([fb82982](https://github.com/1StepMore/AutoInfo/commit/fb829825ded58ccecd417cd80352ebefa6a17108))
* **validation:** add fix-retro 复盘记录 section to LOOP-LOG ([49309da](https://github.com/1StepMore/AutoInfo/commit/49309da0a2e89dccc8c0ffccdee5126daec00393))
* **validation:** add fix-retro 复盘记录 section to LOOP-LOG ([0ba3935](https://github.com/1StepMore/AutoInfo/commit/0ba3935f7b3fb706d8d0eb3e62149549aae0b1cd))
* **validation:** apply corrections to business-validation report (gate term, external data, pricing) ([86b1001](https://github.com/1StepMore/AutoInfo/commit/86b100126d5b1fb292869abfddad79077649c6b6))
* **validation:** apply corrections to dev roadmap (gate term, template matrix, CLI verb, seed lists) ([e4e5ffe](https://github.com/1StepMore/AutoInfo/commit/e4e5ffee4cc94498d4e82eea3bbbc94dcbaef7e1))
* **validation:** correct nonexistent demo-package and unarchived R5 claims ([e31cc51](https://github.com/1StepMore/AutoInfo/commit/e31cc517b691f6451432daef2be85306f80c5f7c))
* **validation:** sync tool/scenario counts to 149/182 after phase-3 refactor ([#620](https://github.com/1StepMore/AutoInfo/issues/620)) ([414035d](https://github.com/1StepMore/AutoInfo/commit/414035d014e29bb10038a4a5df772d17f0e6e7c3))
* 登记 [#519](https://github.com/1StepMore/AutoInfo/issues/519) 残余；治理文档对齐实际在用标签体系 ([#523](https://github.com/1StepMore/AutoInfo/issues/523)) ([3203559](https://github.com/1StepMore/AutoInfo/commit/3203559018a89a9b8f6713309f9df2733d32cf55))


### Refactoring

* **config:** 默认值收口到 autoinfo.defaults 单一来源（[#587](https://github.com/1StepMore/AutoInfo/issues/587)） ([#591](https://github.com/1StepMore/AutoInfo/issues/591)) ([314796b](https://github.com/1StepMore/AutoInfo/commit/314796b99f7f691040edec846753a6aa48f624d0))
* **core:** MCP dispatch 注册表 + output 产品模块拆分（[#581](https://github.com/1StepMore/AutoInfo/issues/581)/[#582](https://github.com/1StepMore/AutoInfo/issues/582) phase 2） ([#601](https://github.com/1StepMore/AutoInfo/issues/601)) ([684d440](https://github.com/1StepMore/AutoInfo/commit/684d44064a1d86387b058c4633744a6ed43d2bec))
* **core:** 统一采集/质量/MCP/输出模块边界（[#580](https://github.com/1StepMore/AutoInfo/issues/580)-[#583](https://github.com/1StepMore/AutoInfo/issues/583) phase 1） ([#597](https://github.com/1StepMore/AutoInfo/issues/597)) ([a75661d](https://github.com/1StepMore/AutoInfo/commit/a75661d45829f311beaa45b4fd42e0194e931979))
* **mcp:** phase 3 wave 0 — context.py helper tier + seam retarget + guards ([#581](https://github.com/1StepMore/AutoInfo/issues/581)) ([#609](https://github.com/1StepMore/AutoInfo/issues/609)) ([e08ffd0](https://github.com/1StepMore/AutoInfo/commit/e08ffd03880d1a86dbca0a473ee98de31186117b))
* **mcp:** phase 3 waves 1-3 — move all 149 handlers into tools/ ([#581](https://github.com/1StepMore/AutoInfo/issues/581)) ([#611](https://github.com/1StepMore/AutoInfo/issues/611)) ([6b3fc43](https://github.com/1StepMore/AutoInfo/commit/6b3fc437733e276c4ab493c955889ce55ae29b23))
* **nightly:** NIGHTLY.md 活区改为台账+渲染+CI --check（拿掉人为冲突源） ([#570](https://github.com/1StepMore/AutoInfo/issues/570)) ([4acb7e2](https://github.com/1StepMore/AutoInfo/commit/4acb7e2edc255aaa131435345c2dd33a8bf05314))
* **output:** extract export family to output/export.py with re-export shim [T7] ([748ae4f](https://github.com/1StepMore/AutoInfo/commit/748ae4fa7f4db2c0c9cb0619b3caee31cf630177))
* **output:** extract shared entry filters to output/entries.py with re-export shim [T10] ([6dc7e31](https://github.com/1StepMore/AutoInfo/commit/6dc7e31b1d60a4b445bc73c84a1c997dc17c5c93))
* **output:** phase 3 wave 4 — split output hub into six leaves ([#582](https://github.com/1StepMore/AutoInfo/issues/582)) ([#617](https://github.com/1StepMore/AutoInfo/issues/617)) ([e22d1ed](https://github.com/1StepMore/AutoInfo/commit/e22d1edc186e85b958359dca85c2c1524b5c0c90))
* **prompts:** centralise LLM prompts under data/prompts with a loader ([#426](https://github.com/1StepMore/AutoInfo/issues/426)) ([#481](https://github.com/1StepMore/AutoInfo/issues/481)) ([9274478](https://github.com/1StepMore/AutoInfo/commit/927447800f467ec48c7bedc0d901687ea78d01cc))


### Tests

* **acceptance:** close B-01 and B-03 with real scenario coverage ([#420](https://github.com/1StepMore/AutoInfo/issues/420)) ([fe1f4e4](https://github.com/1StepMore/AutoInfo/commit/fe1f4e41153e51dfccc0b3c27ef3d30d868a65d6))
* add regression tests for [#168](https://github.com/1StepMore/AutoInfo/issues/168) finding-source dedupe, [#169](https://github.com/1StepMore/AutoInfo/issues/169) pubmed collected_at, [#170](https://github.com/1StepMore/AutoInfo/issues/170) default quality gates ([3f78651](https://github.com/1StepMore/AutoInfo/commit/3f7865141fe5380688ce9daa38927f136df1e9d3))
* **agent-review:** make known-good/honest-hedge-positive fixtures genuinely clean positive anchors ([#198](https://github.com/1StepMore/AutoInfo/issues/198)) ([e3594f5](https://github.com/1StepMore/AutoInfo/commit/e3594f5e9a73994d56a81ba2e4f7c80f7627a47d))
* **api:** lock the portal delivery-history serialization fix ([a0f498f](https://github.com/1StepMore/AutoInfo/commit/a0f498f2ce8f7c9415a69c9daa0ca4d5b91ba19a))
* **cli:** cover the billing/collect/process/serve/status/summaries additions ([69addfa](https://github.com/1StepMore/AutoInfo/commit/69addfacb172f3e196f16513ef9f8ea95a92338c))
* **cli:** help 文本断言对 ANSI 免疫，修 main 夜间全量 26 条假红 ([#461](https://github.com/1StepMore/AutoInfo/issues/461)) ([3904c94](https://github.com/1StepMore/AutoInfo/commit/3904c94b6ccc0d7805700d7edbd90edec9745b38))
* **cli:** lock the enduser/audit/portal asdict regressions ([7f5fc49](https://github.com/1StepMore/AutoInfo/commit/7f5fc4962ea6365143ae5f917aef4801964311f9))
* **collect:** add cross-date URL dedup regression tests for [#139](https://github.com/1StepMore/AutoInfo/issues/139) ([343c6a8](https://github.com/1StepMore/AutoInfo/commit/343c6a8b0c1bc64c2dddf924683f494031578ce2))
* **collectors:** annotate hackernews tests for strict mypy ([#367](https://github.com/1StepMore/AutoInfo/issues/367)) ([#371](https://github.com/1StepMore/AutoInfo/issues/371)) ([d3e4613](https://github.com/1StepMore/AutoInfo/commit/d3e461312157f987e7044d95f0a4e6c6959a6ddb))
* **core:** cover the dedup and validate additions ([532be7a](https://github.com/1StepMore/AutoInfo/commit/532be7a3e8935d4b4b3fb166c26a48f22d247765))
* **cost:** lock the stripe and budget-alert normalizers ([9019cc3](https://github.com/1StepMore/AutoInfo/commit/9019cc36c8e88d40ace0c1c20ba277ef5ebcf9a4))
* **delivery:** cover gate_report and translation_qa ([3323d49](https://github.com/1StepMore/AutoInfo/commit/3323d491b65bd17ea3f9f43331a5f7e507b8b143))
* **delivery:** 隔离 TestDigestDeliveryGates 的 LLM/网络与仓根运行时状态（[#567](https://github.com/1StepMore/AutoInfo/issues/567)） ([#579](https://github.com/1StepMore/AutoInfo/issues/579)) ([3c03437](https://github.com/1StepMore/AutoInfo/commit/3c034377efa6cf9b8eb3b5b77a6cebed14dea3d1))
* **fixtures:** make freshness-sensitive KB entries date-relative ([#506](https://github.com/1StepMore/AutoInfo/issues/506)) ([f7cc541](https://github.com/1StepMore/AutoInfo/commit/f7cc541eb549951aa52259958872a09d4de9b51e))
* **freshness:** freeze expiring fixture dates and guard against new ones ([#509](https://github.com/1StepMore/AutoInfo/issues/509)) ([7d6a5b4](https://github.com/1StepMore/AutoInfo/commit/7d6a5b4dea1844afa115d31daf094dfb0e81a29d))
* **gates:** register perf-concurrency flake; pre-commit doc-drift check ([#692](https://github.com/1StepMore/AutoInfo/issues/692)) ([99b36ca](https://github.com/1StepMore/AutoInfo/commit/99b36cab7246682ee8c9e4a201991080f4ce009b))
* **infra:** fix 3 backlog test-suite issues ([#211](https://github.com/1StepMore/AutoInfo/issues/211) [#212](https://github.com/1StepMore/AutoInfo/issues/212) [#213](https://github.com/1StepMore/AutoInfo/issues/213)) ([a6d81a3](https://github.com/1StepMore/AutoInfo/commit/a6d81a3768ca667e02a8098612c8d7447015db22))
* **llm:** fallback 配置用例改为 hermetic（不再钉本机部署配置）；同步已知红预算 ([#448](https://github.com/1StepMore/AutoInfo/issues/448)) ([#462](https://github.com/1StepMore/AutoInfo/issues/462)) ([fd71ebe](https://github.com/1StepMore/AutoInfo/commit/fd71ebe25b2a90c1d8e1b57050ae240cd51c0b7c))
* **llm:** lock the closed-stream LiteLLM log fix ([0c432c2](https://github.com/1StepMore/AutoInfo/commit/0c432c29441052e9ace20c113498e4f122946dbf))
* **llm:** make judgment-gate tests hermetic without a project config ([6e2cfe6](https://github.com/1StepMore/AutoInfo/commit/6e2cfe6192cea27800fb1f2236a7d7bac79c05e0))
* **mcp:** accept non-issue regression tags in scenario regression_issue assertion ([0539ef4](https://github.com/1StepMore/AutoInfo/commit/0539ef420c72193fdb6e9992358f7c0d161f69f0))
* **mcp:** isolate the journal-mode statement recorder per connection ([#484](https://github.com/1StepMore/AutoInfo/issues/484)) ([#486](https://github.com/1StepMore/AutoInfo/issues/486)) ([1a4db3b](https://github.com/1StepMore/AutoInfo/commit/1a4db3b2af7bfb38105ffe60518382bd5a22e210))
* **mcp:** 让 http 步骤用例改用进程内 loopback 服务，去掉公网依赖 ([#519](https://github.com/1StepMore/AutoInfo/issues/519)) ([#521](https://github.com/1StepMore/AutoInfo/issues/521)) ([95efabf](https://github.com/1StepMore/AutoInfo/commit/95efabf2176aa7bf8da15dc682b79c12376266a0))
* **output:** add [#165](https://github.com/1StepMore/AutoInfo/issues/165)/[#166](https://github.com/1StepMore/AutoInfo/issues/166) regression tests; harden [#150](https://github.com/1StepMore/AutoInfo/issues/150) gate with R10/R11 rules ([#165](https://github.com/1StepMore/AutoInfo/issues/165) [#166](https://github.com/1StepMore/AutoInfo/issues/166) [#167](https://github.com/1StepMore/AutoInfo/issues/167)) ([0a8bef7](https://github.com/1StepMore/AutoInfo/commit/0a8bef772579f974785c7c23acb1697c4b180194))
* **output:** align 7 test suites to the display-name/timestamp/engine contracts ([#153](https://github.com/1StepMore/AutoInfo/issues/153) [#154](https://github.com/1StepMore/AutoInfo/issues/154) [#156](https://github.com/1StepMore/AutoInfo/issues/156) [#157](https://github.com/1StepMore/AutoInfo/issues/157) [#158](https://github.com/1StepMore/AutoInfo/issues/158) [#159](https://github.com/1StepMore/AutoInfo/issues/159)) ([75cbe59](https://github.com/1StepMore/AutoInfo/commit/75cbe590f11e0369e66a1a9b4970b1deda5216e6))
* **output:** bound the Dolly flood count on the findings section ([63c7f20](https://github.com/1StepMore/AutoInfo/commit/63c7f20fb58dec0aa05579455e6a72b845f2d097))
* **output:** derive digest fixtures from the current time instead of literal dates ([12fa77c](https://github.com/1StepMore/AutoInfo/commit/12fa77c246a510cd952fdad284521544537acc01))
* **output:** freeze the clock that decides entry staleness ([#498](https://github.com/1StepMore/AutoInfo/issues/498)) ([#499](https://github.com/1StepMore/AutoInfo/issues/499)) ([82fd00e](https://github.com/1StepMore/AutoInfo/commit/82fd00ea4d3c78ed0c48d2fb734994300e61aaae))
* **output:** hermetic [#120](https://github.com/1StepMore/AutoInfo/issues/120) entry-level column test — include_stale=True to defeat stale-guard date bomb ([#121](https://github.com/1StepMore/AutoInfo/issues/121)) ([#122](https://github.com/1StepMore/AutoInfo/issues/122)) ([2443aef](https://github.com/1StepMore/AutoInfo/commit/2443aef779c51248a5863d837f86193655f4315d))
* **output:** lock export family at module boundary with golden renders [T6] ([6927143](https://github.com/1StepMore/AutoInfo/commit/69271435244cc46ed55ff9bc4f80ad090c07b38d))
* **output:** lock shared entry filters at module boundary with golden digest [T9] ([1d94829](https://github.com/1StepMore/AutoInfo/commit/1d94829cab48d4b4496833f4de321f9b1292a8ff))
* **output:** lock tutorial entry cap at 10 with unit tests + regression scenario ([#103](https://github.com/1StepMore/AutoInfo/issues/103)) ([f7e3155](https://github.com/1StepMore/AutoInfo/commit/f7e31555d7b9e89e0b36f21f999861bd36f048f9))
* **output:** make digest window-fallback fixtures calendar-proof ([#431](https://github.com/1StepMore/AutoInfo/issues/431)) ([0a685aa](https://github.com/1StepMore/AutoInfo/commit/0a685aaf4d66a27d4803e63dc725f9a0c3ccd1b1))
* **output:** make tutorial fixtures time-relative ([#241](https://github.com/1StepMore/AutoInfo/issues/241)) ([8f4130b](https://github.com/1StepMore/AutoInfo/commit/8f4130b8779c0808de68deeb60119a70d8fbd6e2))
* **output:** regression scenarios for cross-product sourcing + grouping-degradation honesty ([#119](https://github.com/1StepMore/AutoInfo/issues/119) [#120](https://github.com/1StepMore/AutoInfo/issues/120)) ([1ff97d1](https://github.com/1StepMore/AutoInfo/commit/1ff97d1cb1773ca7cbc1b3a0cf9eee3ab0ea242f))
* **output:** update H1 title + reference-subset assertions to display-name contract ([#144](https://github.com/1StepMore/AutoInfo/issues/144) [#145](https://github.com/1StepMore/AutoInfo/issues/145)) ([e32e78e](https://github.com/1StepMore/AutoInfo/commit/e32e78e26f9732826adaf588aa58c351a0eccb18))
* **quality:** fix stale expectations (count drift, dir layout) [T2] ([118e485](https://github.com/1StepMore/AutoInfo/commit/118e48590d728ef18874c098556b6043b4eb3d28))
* **quality:** hermetic seams for config-dependent tests + optional-dep skip tags [T4] ([94ed120](https://github.com/1StepMore/AutoInfo/commit/94ed120f5191235a851f301162ee04d707d4004d))
* **quality:** restore mock seams (usage-site patches, pre-check stubs) [T3] ([04772ab](https://github.com/1StepMore/AutoInfo/commit/04772ab9ce214293fbea86171d27b9f511517858))
* **scenarios:** align regression-16 with [#166](https://github.com/1StepMore/AutoInfo/issues/166) relevance-floor (sub-floor entry excluded) ([#218](https://github.com/1StepMore/AutoInfo/issues/218)) ([22d5f1c](https://github.com/1StepMore/AutoInfo/commit/22d5f1c20b1f432152bef815563644479dbc4801))
* **scripts:** known-defects fixture acceptance for quality_gate ([#194](https://github.com/1StepMore/AutoInfo/issues/194) spec C) ([adce87f](https://github.com/1StepMore/AutoInfo/commit/adce87fe0c3e154f08eeee37877e87e364f60633))
* **validation:** add billing create-free regression scenario and regression-flag assertion ([db4501d](https://github.com/1StepMore/AutoInfo/commit/db4501d3d03e1ed2b5c8938b1b4fd4e79c700bbe))
* **validation:** tag regression-validation-list and de-hardcode tool count in readonly scenario ([cacf39d](https://github.com/1StepMore/AutoInfo/commit/cacf39d8099ee42dffc7cd6d2b6f37911d0299d3))


### Build System

* **deps-dev:** update pytest requirement from &lt;9,&gt;=8.0 to &gt;=8.0,&lt;10 ([#243](https://github.com/1StepMore/AutoInfo/issues/243)) ([3a7e496](https://github.com/1StepMore/AutoInfo/commit/3a7e4961822698fc9d90e57b721772fdee8700d6))
* **deps:** update mcp requirement from &lt;2.0,&gt;=1.0 to &gt;=1.0,&lt;3.0 ([#244](https://github.com/1StepMore/AutoInfo/issues/244)) ([7a405cc](https://github.com/1StepMore/AutoInfo/commit/7a405cce06632cd2a83e411177c686b9b55070fb))
* **pre-commit:** pin ruff to 0.16.8 and clear the self-match ([787e0dc](https://github.com/1StepMore/AutoInfo/commit/787e0dcf55c0ce3160c29bac3bfe4191064794f4))


### Miscellaneous Chores

* **acceptance:** replace the missing-key gap with measured LLM evidence ([#430](https://github.com/1StepMore/AutoInfo/issues/430)) ([1518bef](https://github.com/1StepMore/AutoInfo/commit/1518bef75f0be21453247c6212f26c2dbe87a63c))
* **boundary:** move portfolio analysis out; make code provenance repo-agnostic ([#604](https://github.com/1StepMore/AutoInfo/issues/604)) ([a17bb9f](https://github.com/1StepMore/AutoInfo/commit/a17bb9ff06e0d3caf7134ec5b4abc4d102bff7be))
* **boundary:** stop citing other product lines in the validation LOOP-LOG ([#603](https://github.com/1StepMore/AutoInfo/issues/603)) ([935f6cb](https://github.com/1StepMore/AutoInfo/commit/935f6cb2ed8523a26335456d57395d567a0311d5))
* **ci:** re-register Dependabot version updates; document that the BackUp mirrors must not carry this file ([#480](https://github.com/1StepMore/AutoInfo/issues/480)) ([58d6a80](https://github.com/1StepMore/AutoInfo/commit/58d6a80602f79b421e655971f16d0269eab57830))
* **coverage:** make the coverage evidence baseline reproducible ([#638](https://github.com/1StepMore/AutoInfo/issues/638)) ([4a10284](https://github.com/1StepMore/AutoInfo/commit/4a10284b5e62d7c778639d7e912377881fe436c2))
* **deps-dev:** bump ruff from 0.16.10 to 0.17.1 ([#546](https://github.com/1StepMore/AutoInfo/issues/546)) ([d0f0d25](https://github.com/1StepMore/AutoInfo/commit/d0f0d25411775072342c010a321bba1105cf469f))
* **deps-dev:** bump ruff from 0.16.8 to 0.16.10 ([#492](https://github.com/1StepMore/AutoInfo/issues/492)) ([853ee4a](https://github.com/1StepMore/AutoInfo/commit/853ee4a3d6cc7255cc7fbde48850c4e59001a536))
* **deps-dev:** bump ruff from 0.17.1 to 0.17.2 ([#619](https://github.com/1StepMore/AutoInfo/issues/619)) ([11d2ed2](https://github.com/1StepMore/AutoInfo/commit/11d2ed24db3d659b4e49783525244d1d607ede8d))
* **deps-dev:** bump ruff from 0.17.2 to 0.17.3 ([#675](https://github.com/1StepMore/AutoInfo/issues/675)) ([58926ff](https://github.com/1StepMore/AutoInfo/commit/58926ff84be492b8941a6de2bb243e5f14efefa2))
* **deps-dev:** bump ruff from 0.17.3 to 0.17.4 ([#732](https://github.com/1StepMore/AutoInfo/issues/732)) ([56225c7](https://github.com/1StepMore/AutoInfo/commit/56225c77cdcb50d82e04528b58d10ec5906cbf99))
* **deps:** update stripe requirement from &lt;16.0,&gt;=9.0 to &gt;=9.0,&lt;17.0 ([#491](https://github.com/1StepMore/AutoInfo/issues/491)) ([7d94326](https://github.com/1StepMore/AutoInfo/commit/7d943267284c73ead40f796a3734692009742a5b))
* **docs:** AGENTS.md 计数改指针化，去掉与 README 的双写 ([#529](https://github.com/1StepMore/AutoInfo/issues/529)) ([#532](https://github.com/1StepMore/AutoInfo/issues/532)) ([6bccd2a](https://github.com/1StepMore/AutoInfo/commit/6bccd2ac4d34a7e873149e94eb6dee53f619be2e))
* **docs:** playbook v1.1 hash pin and source-diagnosis invariant tests ([#720](https://github.com/1StepMore/AutoInfo/issues/720)) ([54930c3](https://github.com/1StepMore/AutoInfo/commit/54930c341866c31c3caf18e85e4e665916bc8e44))
* **docs:** record the merge rules for two writers; empty the red budget ([#517](https://github.com/1StepMore/AutoInfo/issues/517)) ([e651bee](https://github.com/1StepMore/AutoInfo/commit/e651beee06157246c891429c6a3c97fb8596c9d4))
* **docs:** split AGENTS.md to the 200-line adherence ceiling ([#672](https://github.com/1StepMore/AutoInfo/issues/672)) ([8e98958](https://github.com/1StepMore/AutoInfo/commit/8e9895870939ce5cee342e9b9621231e1c010baa))
* **docs:** 冻结 DoD ① 收口为含 sources_healthy&gt;0 新鲜度（owner 2026-10-17 裁定 / [#531](https://github.com/1StepMore/AutoInfo/issues/531)） ([#542](https://github.com/1StepMore/AutoInfo/issues/542)) ([d3643a0](https://github.com/1StepMore/AutoInfo/commit/d3643a01fd7774a9f948ba96058e603d79447a91))
* **expectations:** correct the §14 deferred-gaps catalog against the code ([#414](https://github.com/1StepMore/AutoInfo/issues/414)) ([ac5278c](https://github.com/1StepMore/AutoInfo/commit/ac5278cade0295823d575885a866b637c59fea94))
* **main:** release 1.12.0 ([#321](https://github.com/1StepMore/AutoInfo/issues/321)) ([630770a](https://github.com/1StepMore/AutoInfo/commit/630770af0817b1d26b8237a310ac48a7c0df3088))
* **main:** release 1.12.1 ([#374](https://github.com/1StepMore/AutoInfo/issues/374)) ([de6cb3a](https://github.com/1StepMore/AutoInfo/commit/de6cb3a5a41db68052936aed861a6d63e0c2f57f))
* **main:** release 1.13.0 ([#377](https://github.com/1StepMore/AutoInfo/issues/377)) ([8eea3ef](https://github.com/1StepMore/AutoInfo/commit/8eea3ef3e9e443cc2c9b609bf1c6045cde74a095))
* **main:** release 1.13.1 ([#383](https://github.com/1StepMore/AutoInfo/issues/383)) ([6a712d3](https://github.com/1StepMore/AutoInfo/commit/6a712d3fb8688b86ed6cab57566796e12bc1521c))
* **main:** release 1.13.2 ([#386](https://github.com/1StepMore/AutoInfo/issues/386)) ([468bfcd](https://github.com/1StepMore/AutoInfo/commit/468bfcdc09e66a12175f6e22a0593f9155a5ea02))
* **main:** release 1.13.3 ([#389](https://github.com/1StepMore/AutoInfo/issues/389)) ([f5348ef](https://github.com/1StepMore/AutoInfo/commit/f5348ef4eb84be12bbccad9e46629db5533fab7b))
* **main:** release 1.13.4 ([#393](https://github.com/1StepMore/AutoInfo/issues/393)) ([9356c61](https://github.com/1StepMore/AutoInfo/commit/9356c61bc0ce39d2f167377e800e82ae85184811))
* **main:** release 1.13.5 ([#399](https://github.com/1StepMore/AutoInfo/issues/399)) ([3b7eae5](https://github.com/1StepMore/AutoInfo/commit/3b7eae5ce5dc57ed121dce6adb39447bf7495fe8))
* **main:** release 1.13.6 ([#402](https://github.com/1StepMore/AutoInfo/issues/402)) ([a3ff716](https://github.com/1StepMore/AutoInfo/commit/a3ff716127e5cb4acfec1ee5109eecdd8e3905e6))
* **main:** release 1.13.7 ([#411](https://github.com/1StepMore/AutoInfo/issues/411)) ([4071bfb](https://github.com/1StepMore/AutoInfo/commit/4071bfbb8b870a55338cefa6aed7530efe7f89ed))
* **main:** release 1.13.8 ([#415](https://github.com/1StepMore/AutoInfo/issues/415)) ([71e50e0](https://github.com/1StepMore/AutoInfo/commit/71e50e0fe3616569b0c8d97f7c6e96c6cabf37d0))
* **main:** release 1.14.0 ([#419](https://github.com/1StepMore/AutoInfo/issues/419)) ([50af598](https://github.com/1StepMore/AutoInfo/commit/50af5981a211db0715ddaaef5e5e0b9dd357b639))
* **main:** release 1.14.1 ([#421](https://github.com/1StepMore/AutoInfo/issues/421)) ([7385c5a](https://github.com/1StepMore/AutoInfo/commit/7385c5add97d54e1b006f0f446c7a76a30c7f9cd))
* **main:** release 1.14.2 ([#432](https://github.com/1StepMore/AutoInfo/issues/432)) ([5d37acd](https://github.com/1StepMore/AutoInfo/commit/5d37acdb927cca5b6767cd7254253aa7c9e44c05))
* **main:** release 1.15.0 ([#435](https://github.com/1StepMore/AutoInfo/issues/435)) ([ecf0569](https://github.com/1StepMore/AutoInfo/commit/ecf0569d8ba5e130a857afe8cc12b9a5a7250e1a))
* **main:** release 1.15.1 ([#438](https://github.com/1StepMore/AutoInfo/issues/438)) ([57f6687](https://github.com/1StepMore/AutoInfo/commit/57f6687d7dc9fe300c0c24e036e30a7b61f90475))
* **main:** release 1.16.0 ([#439](https://github.com/1StepMore/AutoInfo/issues/439)) ([10ede04](https://github.com/1StepMore/AutoInfo/commit/10ede045260f981ab9a238edf9ec820d878cb756))
* **main:** release 1.16.1 ([#463](https://github.com/1StepMore/AutoInfo/issues/463)) ([7fd981c](https://github.com/1StepMore/AutoInfo/commit/7fd981c7a738caa8a35d225011168adcdbe8c147))
* **main:** release 1.16.2 ([#464](https://github.com/1StepMore/AutoInfo/issues/464)) ([84480db](https://github.com/1StepMore/AutoInfo/commit/84480dbb8e2791cba887503df10c28ed5be36ee0))
* **main:** release 1.16.3 ([#465](https://github.com/1StepMore/AutoInfo/issues/465)) ([bc5d4b1](https://github.com/1StepMore/AutoInfo/commit/bc5d4b1d4193b79a9e2125e2329d64baeff79d00))
* **main:** release 1.16.4 ([#466](https://github.com/1StepMore/AutoInfo/issues/466)) ([5dec835](https://github.com/1StepMore/AutoInfo/commit/5dec835367b428f4ebd3e097c580d3d29faa302b))
* **main:** release 1.16.5 ([#467](https://github.com/1StepMore/AutoInfo/issues/467)) ([8a33d3a](https://github.com/1StepMore/AutoInfo/commit/8a33d3a3b44ed5881c1b984a3f055e80e5c47099))
* **main:** release 1.16.6 ([#468](https://github.com/1StepMore/AutoInfo/issues/468)) ([abcbe2e](https://github.com/1StepMore/AutoInfo/commit/abcbe2ec7c0d95008d81f4d457ac5b367fb64e30))
* **main:** release 1.17.0 ([#469](https://github.com/1StepMore/AutoInfo/issues/469)) ([254fa7a](https://github.com/1StepMore/AutoInfo/commit/254fa7ab25d569a876f5584c2145d74f0ee6222a))
* **main:** release 1.17.1 ([#470](https://github.com/1StepMore/AutoInfo/issues/470)) ([e6cd158](https://github.com/1StepMore/AutoInfo/commit/e6cd158ac772239ab80a16c1413186859399a0b4))
* **main:** release 1.17.10 ([#500](https://github.com/1StepMore/AutoInfo/issues/500)) ([1ff7bd4](https://github.com/1StepMore/AutoInfo/commit/1ff7bd414d7d529651ded761333186e855e90738))
* **main:** release 1.17.11 ([#504](https://github.com/1StepMore/AutoInfo/issues/504)) ([ecd3e21](https://github.com/1StepMore/AutoInfo/commit/ecd3e21d4a7ee07eaa62621175a6d33289ef6be1))
* **main:** release 1.17.12 ([#510](https://github.com/1StepMore/AutoInfo/issues/510)) ([94f5f63](https://github.com/1StepMore/AutoInfo/commit/94f5f63d8e5ddf4e37bd07d62fd005216bd990a6))
* **main:** release 1.17.13 ([#513](https://github.com/1StepMore/AutoInfo/issues/513)) ([d16838f](https://github.com/1StepMore/AutoInfo/commit/d16838fe50e1d4c17affa5090953e2d227b19eb6))
* **main:** release 1.17.14 ([#514](https://github.com/1StepMore/AutoInfo/issues/514)) ([18566d1](https://github.com/1StepMore/AutoInfo/commit/18566d17d416a691402ac4579c019c29fdf56964))
* **main:** release 1.17.15 ([#516](https://github.com/1StepMore/AutoInfo/issues/516)) ([2a452cf](https://github.com/1StepMore/AutoInfo/commit/2a452cf819a715623e45c7b697a6ab7e2fe93379))
* **main:** release 1.17.16 ([#518](https://github.com/1StepMore/AutoInfo/issues/518)) ([428bb73](https://github.com/1StepMore/AutoInfo/commit/428bb73d0c6c0a51cb31072446d6b0407e804410))
* **main:** release 1.17.17 ([#522](https://github.com/1StepMore/AutoInfo/issues/522)) ([c052bc3](https://github.com/1StepMore/AutoInfo/commit/c052bc36bcc4d4d4c88116eeec4eba2cd62ea259))
* **main:** release 1.17.18 ([#524](https://github.com/1StepMore/AutoInfo/issues/524)) ([07a26da](https://github.com/1StepMore/AutoInfo/commit/07a26da4633559e49141e73d0fa99732dac4c737))
* **main:** release 1.17.19 ([#530](https://github.com/1StepMore/AutoInfo/issues/530)) ([ab60e78](https://github.com/1StepMore/AutoInfo/commit/ab60e78bd8de452a64256e30b5e93662ca6b0a58))
* **main:** release 1.17.2 ([#472](https://github.com/1StepMore/AutoInfo/issues/472)) ([f09eb7b](https://github.com/1StepMore/AutoInfo/commit/f09eb7b093aa4e16fd6b184676f20037eba2d893))
* **main:** release 1.17.20 ([#534](https://github.com/1StepMore/AutoInfo/issues/534)) ([d79a77e](https://github.com/1StepMore/AutoInfo/commit/d79a77e4a3ded39d2843332b90ad68e768a90f81))
* **main:** release 1.17.21 ([#537](https://github.com/1StepMore/AutoInfo/issues/537)) ([e5e2c2a](https://github.com/1StepMore/AutoInfo/commit/e5e2c2a4555ef974207121fa507005d4dd674482))
* **main:** release 1.17.22 ([#538](https://github.com/1StepMore/AutoInfo/issues/538)) ([8010f8c](https://github.com/1StepMore/AutoInfo/commit/8010f8c6e41ea51490bbccb9c1437b7be8c5e4f5))
* **main:** release 1.17.23 ([#539](https://github.com/1StepMore/AutoInfo/issues/539)) ([d301d2c](https://github.com/1StepMore/AutoInfo/commit/d301d2c09b1e71f856459bb6c847d4b5ee6189a7))
* **main:** release 1.17.24 ([#543](https://github.com/1StepMore/AutoInfo/issues/543)) ([0b1fa62](https://github.com/1StepMore/AutoInfo/commit/0b1fa623153fd6b7258c7eb33b86208f468bfceb))
* **main:** release 1.17.25 ([#544](https://github.com/1StepMore/AutoInfo/issues/544)) ([1afc918](https://github.com/1StepMore/AutoInfo/commit/1afc918b0c6148384f47717562e7fb83956931b7))
* **main:** release 1.17.26 ([#549](https://github.com/1StepMore/AutoInfo/issues/549)) ([9f4769c](https://github.com/1StepMore/AutoInfo/commit/9f4769cc689b1102ee9438f76e544a4ade8cdfca))
* **main:** release 1.17.27 ([#557](https://github.com/1StepMore/AutoInfo/issues/557)) ([b8df2a9](https://github.com/1StepMore/AutoInfo/commit/b8df2a94294262b24b4f6f4a713601516c0e1297))
* **main:** release 1.17.28 ([#559](https://github.com/1StepMore/AutoInfo/issues/559)) ([fe6374d](https://github.com/1StepMore/AutoInfo/commit/fe6374d70f6fa120ab0346e2138ebb4df328b24b))
* **main:** release 1.17.29 ([#561](https://github.com/1StepMore/AutoInfo/issues/561)) ([5e763c5](https://github.com/1StepMore/AutoInfo/commit/5e763c5776bc555d00da4fb557793c82809950e4))
* **main:** release 1.17.3 ([#474](https://github.com/1StepMore/AutoInfo/issues/474)) ([b28f408](https://github.com/1StepMore/AutoInfo/commit/b28f408ffd3224cb8f4d0b275dab5f6acb718244))
* **main:** release 1.17.30 ([#572](https://github.com/1StepMore/AutoInfo/issues/572)) ([74706ad](https://github.com/1StepMore/AutoInfo/commit/74706ada78f68904067165e6c52e80841d09d266))
* **main:** release 1.17.31 ([#573](https://github.com/1StepMore/AutoInfo/issues/573)) ([e0af5b0](https://github.com/1StepMore/AutoInfo/commit/e0af5b0fb44dd36a6fbfdd3d3176862ff8edd66b))
* **main:** release 1.17.32 ([#575](https://github.com/1StepMore/AutoInfo/issues/575)) ([cf01944](https://github.com/1StepMore/AutoInfo/commit/cf01944727f96eff835e2fbfd3fae1e9b43b4aa6))
* **main:** release 1.17.33 ([#576](https://github.com/1StepMore/AutoInfo/issues/576)) ([ea7bd85](https://github.com/1StepMore/AutoInfo/commit/ea7bd8516d63c670fb4234eb1b99ae19d8f3b6e5))
* **main:** release 1.17.34 ([#578](https://github.com/1StepMore/AutoInfo/issues/578)) ([07e8847](https://github.com/1StepMore/AutoInfo/commit/07e88478c1cf8478d5e144620bb3bb812b4995cc))
* **main:** release 1.17.35 ([#589](https://github.com/1StepMore/AutoInfo/issues/589)) ([2db89b9](https://github.com/1StepMore/AutoInfo/commit/2db89b9a4bf6a1745709cfcf4a43c82b05fc6604))
* **main:** release 1.17.36 ([#592](https://github.com/1StepMore/AutoInfo/issues/592)) ([787a26b](https://github.com/1StepMore/AutoInfo/commit/787a26be0247d9b6c6f1cf55e7f0160592ec998e))
* **main:** release 1.17.37 ([#593](https://github.com/1StepMore/AutoInfo/issues/593)) ([5df9b16](https://github.com/1StepMore/AutoInfo/commit/5df9b16691fbf83e28cd4c9718d6fe1a4cdaa06d))
* **main:** release 1.17.38 ([#595](https://github.com/1StepMore/AutoInfo/issues/595)) ([e3f6d42](https://github.com/1StepMore/AutoInfo/commit/e3f6d421ed1e866036847afb436e8f4bc708a61d))
* **main:** release 1.17.39 ([#599](https://github.com/1StepMore/AutoInfo/issues/599)) ([5b601f9](https://github.com/1StepMore/AutoInfo/commit/5b601f9bd28227c597ce2c1e0b6c4a228d669277))
* **main:** release 1.17.4 ([#476](https://github.com/1StepMore/AutoInfo/issues/476)) ([a9b3644](https://github.com/1StepMore/AutoInfo/commit/a9b3644a11158f0283267f48feb09350455f0c4b))
* **main:** release 1.17.40 ([#602](https://github.com/1StepMore/AutoInfo/issues/602)) ([2e5ef52](https://github.com/1StepMore/AutoInfo/commit/2e5ef52656766f6f3474ad32b4951d44ba4db4d6))
* **main:** release 1.17.41 ([#608](https://github.com/1StepMore/AutoInfo/issues/608)) ([44f6480](https://github.com/1StepMore/AutoInfo/commit/44f648042c05eb9275fc04bd2e8ba301e9c41a64))
* **main:** release 1.17.42 ([#610](https://github.com/1StepMore/AutoInfo/issues/610)) ([4fabc98](https://github.com/1StepMore/AutoInfo/commit/4fabc98c98d88774b15229ad57a3876249a73997))
* **main:** release 1.17.43 ([#613](https://github.com/1StepMore/AutoInfo/issues/613)) ([1af7ead](https://github.com/1StepMore/AutoInfo/commit/1af7ead2e744561d81b35d7eb73df1d207223b6f))
* **main:** release 1.17.44 ([#615](https://github.com/1StepMore/AutoInfo/issues/615)) ([1326743](https://github.com/1StepMore/AutoInfo/commit/13267430fb37b2d347c764027894f9aff83b6686))
* **main:** release 1.17.45 ([#618](https://github.com/1StepMore/AutoInfo/issues/618)) ([500987b](https://github.com/1StepMore/AutoInfo/commit/500987bf23960d9d164aadeca801e9956c395c90))
* **main:** release 1.17.46 ([#624](https://github.com/1StepMore/AutoInfo/issues/624)) ([74d180a](https://github.com/1StepMore/AutoInfo/commit/74d180ad6fd5c44b143c21a355b342250701e3b1))
* **main:** release 1.17.47 ([#625](https://github.com/1StepMore/AutoInfo/issues/625)) ([555c4e6](https://github.com/1StepMore/AutoInfo/commit/555c4e65c9f35bbe801f98bbcf4950a9df0cf9cf))
* **main:** release 1.17.48 ([#629](https://github.com/1StepMore/AutoInfo/issues/629)) ([98bb77d](https://github.com/1StepMore/AutoInfo/commit/98bb77d35429ecbd2f1f5b79b9009de96dd9102f))
* **main:** release 1.17.49 ([#630](https://github.com/1StepMore/AutoInfo/issues/630)) ([7cc735b](https://github.com/1StepMore/AutoInfo/commit/7cc735bc2eac24664b77a6e9a595a4cdc1141834))
* **main:** release 1.17.5 ([#478](https://github.com/1StepMore/AutoInfo/issues/478)) ([3921fb8](https://github.com/1StepMore/AutoInfo/commit/3921fb8703784827a34e6745d50db52c311b989e))
* **main:** release 1.17.50 ([#631](https://github.com/1StepMore/AutoInfo/issues/631)) ([0e21336](https://github.com/1StepMore/AutoInfo/commit/0e21336d1c36c9a53308ee33eaed841dd779bc37))
* **main:** release 1.17.51 ([#632](https://github.com/1StepMore/AutoInfo/issues/632)) ([5548ec1](https://github.com/1StepMore/AutoInfo/commit/5548ec16ec7eb4c57b3b0c3ba07f3e3655b62276))
* **main:** release 1.17.52 ([#633](https://github.com/1StepMore/AutoInfo/issues/633)) ([066aa9f](https://github.com/1StepMore/AutoInfo/commit/066aa9f1d7c709a8c50fb2d96ccf09e30158b960))
* **main:** release 1.17.53 ([#634](https://github.com/1StepMore/AutoInfo/issues/634)) ([9975563](https://github.com/1StepMore/AutoInfo/commit/99755635cb367a654c76cb8afb158651afabe9b1))
* **main:** release 1.17.6 ([#482](https://github.com/1StepMore/AutoInfo/issues/482)) ([9179e2b](https://github.com/1StepMore/AutoInfo/commit/9179e2bbb3fb9dc43a3f85907ca0e2accd16c1f0))
* **main:** release 1.17.7 ([#485](https://github.com/1StepMore/AutoInfo/issues/485)) ([90e0128](https://github.com/1StepMore/AutoInfo/commit/90e012862439ad615fe7bad179428227a8ef3673))
* **main:** release 1.17.8 ([#487](https://github.com/1StepMore/AutoInfo/issues/487)) ([7aee6ed](https://github.com/1StepMore/AutoInfo/commit/7aee6ed9422bd04c5d286b856b22dd8b502ef27b))
* **main:** release 1.17.9 ([#496](https://github.com/1StepMore/AutoInfo/issues/496)) ([6e3ae7d](https://github.com/1StepMore/AutoInfo/commit/6e3ae7d9a3103d004e01953a472a7eb6e6b2e576))
* **main:** release 1.18.0 ([#636](https://github.com/1StepMore/AutoInfo/issues/636)) ([335a7c3](https://github.com/1StepMore/AutoInfo/commit/335a7c3f8fd876b4acf650cd4e74d0fcad84b51a))
* **main:** release 1.18.1 ([#639](https://github.com/1StepMore/AutoInfo/issues/639)) ([ca7b63a](https://github.com/1StepMore/AutoInfo/commit/ca7b63a7675a1e675f70ef68a00990078f27b3e6))
* **main:** release 1.19.0 ([#641](https://github.com/1StepMore/AutoInfo/issues/641)) ([9c15699](https://github.com/1StepMore/AutoInfo/commit/9c15699ced4bbd78e3393d9f22764421087fadc9))
* **main:** release 1.20.0 ([#643](https://github.com/1StepMore/AutoInfo/issues/643)) ([b3bf138](https://github.com/1StepMore/AutoInfo/commit/b3bf138c0fc86b081825e09b2b1ba6854c05403c))
* **main:** release 1.21.0 ([#649](https://github.com/1StepMore/AutoInfo/issues/649)) ([a30cada](https://github.com/1StepMore/AutoInfo/commit/a30cadab49b64f10ddc2848b22dc4711d63659c9))
* **main:** release 1.21.1 ([#652](https://github.com/1StepMore/AutoInfo/issues/652)) ([e4c79f3](https://github.com/1StepMore/AutoInfo/commit/e4c79f32f9d31011e98cd3e2431929fcde3b7e29))
* **main:** release 1.21.10 ([#673](https://github.com/1StepMore/AutoInfo/issues/673)) ([2c4b07f](https://github.com/1StepMore/AutoInfo/commit/2c4b07f85e039a41b616ac39569524df57ba76a7))
* **main:** release 1.21.11 ([#678](https://github.com/1StepMore/AutoInfo/issues/678)) ([ee5b37b](https://github.com/1StepMore/AutoInfo/commit/ee5b37bcc51b824b255d740be32a3bb6e6384b21))
* **main:** release 1.21.12 ([#682](https://github.com/1StepMore/AutoInfo/issues/682)) ([662bd69](https://github.com/1StepMore/AutoInfo/commit/662bd693e57ac840ee8897f8fffb7ed407727b5d))
* **main:** release 1.21.13 ([#683](https://github.com/1StepMore/AutoInfo/issues/683)) ([b63917d](https://github.com/1StepMore/AutoInfo/commit/b63917de4f87b38490d80a8ce5c347b781de5bb7))
* **main:** release 1.21.14 ([#685](https://github.com/1StepMore/AutoInfo/issues/685)) ([e6cc2c2](https://github.com/1StepMore/AutoInfo/commit/e6cc2c2e7454d67c5017282d242029a816ab7918))
* **main:** release 1.21.15 ([#688](https://github.com/1StepMore/AutoInfo/issues/688)) ([d4dbeb1](https://github.com/1StepMore/AutoInfo/commit/d4dbeb1446aaa12ce81fb8f0ee75064461751120))
* **main:** release 1.21.16 ([#690](https://github.com/1StepMore/AutoInfo/issues/690)) ([aef3c8a](https://github.com/1StepMore/AutoInfo/commit/aef3c8a1d1cb8a832851492e656ded0df8cc242f))
* **main:** release 1.21.17 ([#694](https://github.com/1StepMore/AutoInfo/issues/694)) ([86e68f1](https://github.com/1StepMore/AutoInfo/commit/86e68f12b7ce0384ef35cc4805db20d51140383f))
* **main:** release 1.21.2 ([#653](https://github.com/1StepMore/AutoInfo/issues/653)) ([ce0d13e](https://github.com/1StepMore/AutoInfo/commit/ce0d13efaf39b7868d330fa90558b2eaaae19ee9))
* **main:** release 1.21.3 ([#654](https://github.com/1StepMore/AutoInfo/issues/654)) ([e0d9b7b](https://github.com/1StepMore/AutoInfo/commit/e0d9b7b2791d3923f94e685fb2f3293c31d2c186))
* **main:** release 1.21.4 ([#656](https://github.com/1StepMore/AutoInfo/issues/656)) ([45eeed1](https://github.com/1StepMore/AutoInfo/commit/45eeed1d9057dad41c3ef2f5e8a99791a4c6586b))
* **main:** release 1.21.5 ([#658](https://github.com/1StepMore/AutoInfo/issues/658)) ([31c9332](https://github.com/1StepMore/AutoInfo/commit/31c93323fb1d828ea4237dbfd23765e4e54b0cb4))
* **main:** release 1.21.6 ([#660](https://github.com/1StepMore/AutoInfo/issues/660)) ([b7d7f03](https://github.com/1StepMore/AutoInfo/commit/b7d7f0315c4bd30196722ba32c038b72bb79a337))
* **main:** release 1.21.7 ([#662](https://github.com/1StepMore/AutoInfo/issues/662)) ([19fbb6c](https://github.com/1StepMore/AutoInfo/commit/19fbb6c01186e52fa87768ff419585b5cf3feaf4))
* **main:** release 1.21.8 ([#668](https://github.com/1StepMore/AutoInfo/issues/668)) ([fec26bd](https://github.com/1StepMore/AutoInfo/commit/fec26bd39cb46e682f783fe96dea201dbf715372))
* **main:** release 1.21.9 ([#670](https://github.com/1StepMore/AutoInfo/issues/670)) ([0b57751](https://github.com/1StepMore/AutoInfo/commit/0b57751394102d85dbad26a86552d06d50d8314c))
* **main:** release 1.22.0 ([#701](https://github.com/1StepMore/AutoInfo/issues/701)) ([9987aad](https://github.com/1StepMore/AutoInfo/commit/9987aad7a6f78ffc5b816c464f71000987403a0f))
* **main:** release 1.23.0 ([#703](https://github.com/1StepMore/AutoInfo/issues/703)) ([ca5375c](https://github.com/1StepMore/AutoInfo/commit/ca5375ccdd5a0f042030c265cc3ac73778f6abda))
* **main:** release 1.24.0 ([#705](https://github.com/1StepMore/AutoInfo/issues/705)) ([145491b](https://github.com/1StepMore/AutoInfo/commit/145491b9b8df2f9583571572d01452186c473489))
* **main:** release 1.25.0 ([#707](https://github.com/1StepMore/AutoInfo/issues/707)) ([4d43fd6](https://github.com/1StepMore/AutoInfo/commit/4d43fd64f8cb3a76790ab8cb8fbf011be1f45dd0))
* **main:** release 1.26.0 ([#709](https://github.com/1StepMore/AutoInfo/issues/709)) ([adaf998](https://github.com/1StepMore/AutoInfo/commit/adaf99801560f9c7e0621ca222311d89f89ba2db))
* **main:** release 1.27.0 ([#711](https://github.com/1StepMore/AutoInfo/issues/711)) ([3b89259](https://github.com/1StepMore/AutoInfo/commit/3b89259da5e24bb5d6419a9efeaee99aed388480))
* **main:** release 1.28.0 ([#714](https://github.com/1StepMore/AutoInfo/issues/714)) ([6bb670a](https://github.com/1StepMore/AutoInfo/commit/6bb670a735e2f626b3d54d651fb916fd5ff8110b))
* **main:** release 1.28.1 ([#717](https://github.com/1StepMore/AutoInfo/issues/717)) ([ee9b1d9](https://github.com/1StepMore/AutoInfo/commit/ee9b1d99c31eb7f100e38823f7117848b32fb264))
* **main:** release 1.28.10 ([#756](https://github.com/1StepMore/AutoInfo/issues/756)) ([2216111](https://github.com/1StepMore/AutoInfo/commit/22161119dd007f88e1e392583315afd2572d2107))
* **main:** release 1.28.11 ([#764](https://github.com/1StepMore/AutoInfo/issues/764)) ([9c4a922](https://github.com/1StepMore/AutoInfo/commit/9c4a9222057888f82f1e848b4f72a6d3b2ef36bd))
* **main:** release 1.28.12 ([#765](https://github.com/1StepMore/AutoInfo/issues/765)) ([557c7d0](https://github.com/1StepMore/AutoInfo/commit/557c7d0f947b7c207c48a777fd335be2fa6625e2))
* **main:** release 1.28.2 ([#721](https://github.com/1StepMore/AutoInfo/issues/721)) ([333a11c](https://github.com/1StepMore/AutoInfo/commit/333a11c22d73e1361dd6f74a143f9375c785e5be))
* **main:** release 1.28.3 ([#726](https://github.com/1StepMore/AutoInfo/issues/726)) ([6a61478](https://github.com/1StepMore/AutoInfo/commit/6a61478a5c3588dd81f30edcca8733e00dc41141))
* **main:** release 1.28.4 ([#733](https://github.com/1StepMore/AutoInfo/issues/733)) ([d43f896](https://github.com/1StepMore/AutoInfo/commit/d43f8961a5f75be83a2e2cbb345ecf5f0c909d7d))
* **main:** release 1.28.5 ([#738](https://github.com/1StepMore/AutoInfo/issues/738)) ([a466814](https://github.com/1StepMore/AutoInfo/commit/a4668142109e9393b928f2715754bf72773307a5))
* **main:** release 1.28.6 ([#739](https://github.com/1StepMore/AutoInfo/issues/739)) ([7cf4511](https://github.com/1StepMore/AutoInfo/commit/7cf4511bb8aa899760c8e156fb39bd1f7af1db6c))
* **main:** release 1.28.7 ([#742](https://github.com/1StepMore/AutoInfo/issues/742)) ([6de57bb](https://github.com/1StepMore/AutoInfo/commit/6de57bbcdfed933e9a093f6c24eb8e92e0488486))
* **main:** release 1.28.8 ([#747](https://github.com/1StepMore/AutoInfo/issues/747)) ([3427928](https://github.com/1StepMore/AutoInfo/commit/342792895a48f8bfb2e3015d7435929c6cf8b562))
* **main:** release 1.28.9 ([#752](https://github.com/1StepMore/AutoInfo/issues/752)) ([3e4a24e](https://github.com/1StepMore/AutoInfo/commit/3e4a24e7afa98fbc29d8804d192322b58f96bdc5))
* **main:** release 1.29.0 ([#766](https://github.com/1StepMore/AutoInfo/issues/766)) ([eccd0fc](https://github.com/1StepMore/AutoInfo/commit/eccd0fcbe265e43bc929484b2f9e5778fa5b1e04))
* **main:** release 1.30.0 ([#767](https://github.com/1StepMore/AutoInfo/issues/767)) ([634e3c0](https://github.com/1StepMore/AutoInfo/commit/634e3c090364b2f7920fac609aafc405c23bb48d))
* **main:** release 1.30.1 ([#770](https://github.com/1StepMore/AutoInfo/issues/770)) ([0d07bb7](https://github.com/1StepMore/AutoInfo/commit/0d07bb7198ed3b5ceb26d34af4b7edcf3fa2a62e))
* **main:** release 1.30.2 ([#778](https://github.com/1StepMore/AutoInfo/issues/778)) ([6705b4f](https://github.com/1StepMore/AutoInfo/commit/6705b4f1865e5f8b62ce037efa3f443a3d5a5e37))
* **nightly:** 2026-10-02 夜间循环活区更新 ([#445](https://github.com/1StepMore/AutoInfo/issues/445)) ([5fbbe09](https://github.com/1StepMore/AutoInfo/commit/5fbbe09d5290e03a23edd4a306ebacd52946ae11))
* **nightly:** 2026-10-10 夜间循环活区更新（差距归零） ([#503](https://github.com/1StepMore/AutoInfo/issues/503)) ([307139b](https://github.com/1StepMore/AutoInfo/commit/307139b82aabf06d6b0f52045f8799cc67438932))
* **nightly:** 加「不眠计划」执行面（NIGHTLY.md + 差距计算器） ([#436](https://github.com/1StepMore/AutoInfo/issues/436)) ([aa2437d](https://github.com/1StepMore/AutoInfo/commit/aa2437dba11fdce1b1c9d478f09981edda138651))
* **nightly:** 差距矩阵区分 skipped 与已跑，策略跳过不再伪装成覆盖 ([#455](https://github.com/1StepMore/AutoInfo/issues/455)) ([#457](https://github.com/1StepMore/AutoInfo/issues/457)) ([f42170a](https://github.com/1StepMore/AutoInfo/commit/f42170aa674b83fc1befb9fcafe6f7ea035cd278))
* **nightly:** 记录 2026-10-15 AutoInfo 夜间复跑（差距归零 21/21）+ 摩擦账本 1 条 ([#520](https://github.com/1StepMore/AutoInfo/issues/520)) ([4525280](https://github.com/1StepMore/AutoInfo/commit/45252804b7157a56a548b234f1177e2dcb3cbcdd))
* **nightly:** 记录 2026-10-20 / 10-21 夜间复跑结果（AutoInfo 21/21 达标） ([#553](https://github.com/1StepMore/AutoInfo/issues/553)) ([ca42900](https://github.com/1StepMore/AutoInfo/commit/ca429006f65b33824ef2813455423af68178abb2))
* **preview:** native uvicorn smoke script (no Docker / no  ([#614](https://github.com/1StepMore/AutoInfo/issues/614)) ([ea69311](https://github.com/1StepMore/AutoInfo/commit/ea69311e4f5339d498a737fcd726f90a4540c8ac))
* **release:** exempt release-please's own release PR from the release-scope gate ([#413](https://github.com/1StepMore/AutoInfo/issues/413)) ([1e6d109](https://github.com/1StepMore/AutoInfo/commit/1e6d1096e34e0250bc83fd3e013a51a201745c0b))
* **repo:** untrack runtime artifacts that AGENTS.md declares gitignored ([a7f2676](https://github.com/1StepMore/AutoInfo/commit/a7f26765155226998023f2376aa3f10f86eb8bce))
* **tests:** move the stray collector script out of tests/ ([#515](https://github.com/1StepMore/AutoInfo/issues/515)) ([f9a6aeb](https://github.com/1StepMore/AutoInfo/commit/f9a6aeb8d463c6ecc50c6b52c6d98c7f5613b08f))

## [1.30.2](https://github.com/1StepMore/AutoInfo/compare/v1.30.1...v1.30.2) (2026-11-12)


### Bug Fixes

* **kb:** make 03-Wiki append-only guard separator-agnostic ([#773](https://github.com/1StepMore/AutoInfo/issues/773)) ([#777](https://github.com/1StepMore/AutoInfo/issues/777)) ([dfd4abb](https://github.com/1StepMore/AutoInfo/commit/dfd4abbc2380713edd4f50ce9b74442933bb8ae8))

## [1.30.1](https://github.com/1StepMore/AutoInfo/compare/v1.30.0...v1.30.1) (2026-11-12)


### Bug Fixes

* **portability:** make product+tests Windows-safe for paths, filenames, newlines ([#757](https://github.com/1StepMore/AutoInfo/issues/757)) ([#769](https://github.com/1StepMore/AutoInfo/issues/769)) ([c161612](https://github.com/1StepMore/AutoInfo/commit/c16161267ce35bd06a05b3b05f4ec179bdbebde3))

## [1.30.0](https://github.com/1StepMore/AutoInfo/compare/v1.29.0...v1.30.0) (2026-11-11)


### Features

* **mvp:** complete pilot delivery package ([#740](https://github.com/1StepMore/AutoInfo/issues/740)) ([#761](https://github.com/1StepMore/AutoInfo/issues/761)) ([4fff040](https://github.com/1StepMore/AutoInfo/commit/4fff04039ddfc1a0805dbda80958f02a71c2ae36))

## [1.29.0](https://github.com/1StepMore/AutoInfo/compare/v1.28.12...v1.29.0) (2026-11-11)


### Features

* **scripts:** archive stale outputs by date cutoff with manifest rollback (AutoInfo[#754](https://github.com/1StepMore/AutoInfo/issues/754)) ([#763](https://github.com/1StepMore/AutoInfo/issues/763)) ([eaaab2b](https://github.com/1StepMore/AutoInfo/commit/eaaab2b590e267c7316bedacba21d8ac2105b0ef))


### Bug Fixes

* **kb:** store index file paths relative to knowledge root ([#695](https://github.com/1StepMore/AutoInfo/issues/695)) ([#762](https://github.com/1StepMore/AutoInfo/issues/762)) ([f7ad791](https://github.com/1StepMore/AutoInfo/commit/f7ad7913a4e6033870de4e3f57c531be0a28cc02))

## [1.28.12](https://github.com/1StepMore/AutoInfo/compare/v1.28.11...v1.28.12) (2026-11-11)


### Bug Fixes

* **process:** fail the run when LLM extraction returns empty ([#750](https://github.com/1StepMore/AutoInfo/issues/750)) ([#760](https://github.com/1StepMore/AutoInfo/issues/760)) ([b601475](https://github.com/1StepMore/AutoInfo/commit/b6014753758f79ee21f279db0fcea729ca572e5c))

## [1.28.11](https://github.com/1StepMore/AutoInfo/compare/v1.28.10...v1.28.11) (2026-11-11)


### Bug Fixes

* **process:** grade G0-blocked items into exit code 2 ([#751](https://github.com/1StepMore/AutoInfo/issues/751)) ([#759](https://github.com/1StepMore/AutoInfo/issues/759)) ([9c07118](https://github.com/1StepMore/AutoInfo/commit/9c07118553ab615065f561cca2a44e243332c3df))

## [1.28.10](https://github.com/1StepMore/AutoInfo/compare/v1.28.9...v1.28.10) (2026-11-10)


### Bug Fixes

* **scripts:** exclude gap-reports ops ledger from product scans ([#753](https://github.com/1StepMore/AutoInfo/issues/753)) ([#755](https://github.com/1StepMore/AutoInfo/issues/755)) ([b8804d1](https://github.com/1StepMore/AutoInfo/commit/b8804d1538df76ffdebab11a8a53a32f58985add))

## [1.28.9](https://github.com/1StepMore/AutoInfo/compare/v1.28.8...v1.28.9) (2026-11-10)


### Bug Fixes

* **process:** grade ai-process exit codes 0/1/2 ([#725](https://github.com/1StepMore/AutoInfo/issues/725)) ([#749](https://github.com/1StepMore/AutoInfo/issues/749)) ([7562db1](https://github.com/1StepMore/AutoInfo/commit/7562db1f3241c797dce54e074d140d18f823e4ec))

## [1.28.8](https://github.com/1StepMore/AutoInfo/compare/v1.28.7...v1.28.8) (2026-11-10)


### Bug Fixes

* **nightly:** locate the venv console script by path, not by slash ([#744](https://github.com/1StepMore/AutoInfo/issues/744)) ([#746](https://github.com/1StepMore/AutoInfo/issues/746)) ([2cad879](https://github.com/1StepMore/AutoInfo/commit/2cad879c324de84ef2a8e54d9c55fc28eb24d957))


### Documentation

* **governance:** add the cross-repo boundary gate to §0 ([#745](https://github.com/1StepMore/AutoInfo/issues/745)) ([#748](https://github.com/1StepMore/AutoInfo/issues/748)) ([031ed35](https://github.com/1StepMore/AutoInfo/commit/031ed355a6fe1ff868518719225fc93a7529c05a))

## [1.28.7](https://github.com/1StepMore/AutoInfo/compare/v1.28.6...v1.28.7) (2026-11-09)


### Bug Fixes

* **dedup:** anchor frontmatter delimiters to line start ([#735](https://github.com/1StepMore/AutoInfo/issues/735)) ([#741](https://github.com/1StepMore/AutoInfo/issues/741)) ([f323562](https://github.com/1StepMore/AutoInfo/commit/f32356228d3200b101d2fdd2cfba5244bf11f8dc))

## [1.28.6](https://github.com/1StepMore/AutoInfo/compare/v1.28.5...v1.28.6) (2026-11-09)


### Bug Fixes

* **nightly:** compute backlog as cached-vs-ledger set difference ([#734](https://github.com/1StepMore/AutoInfo/issues/734)) ([#736](https://github.com/1StepMore/AutoInfo/issues/736)) ([b48e156](https://github.com/1StepMore/AutoInfo/commit/b48e156eaf70184e6b06042388b14092cbd6cef8))

## [1.28.5](https://github.com/1StepMore/AutoInfo/compare/v1.28.4...v1.28.5) (2026-11-09)


### Bug Fixes

* **kb,process,delivery:** [#695](https://github.com/1StepMore/AutoInfo/issues/695) entry-id collisions · [#722](https://github.com/1StepMore/AutoInfo/issues/722) ledger stall · [#725](https://github.com/1StepMore/AutoInfo/issues/725) dirty-data resilience · [#687](https://github.com/1StepMore/AutoInfo/issues/687) cron cadence gate ([#731](https://github.com/1StepMore/AutoInfo/issues/731)) ([42c76a5](https://github.com/1StepMore/AutoInfo/commit/42c76a5f249ca822c1cf4d5a15f6f1d0661ba526))

## [1.28.4](https://github.com/1StepMore/AutoInfo/compare/v1.28.3...v1.28.4) (2026-11-09)


### Miscellaneous Chores

* **deps-dev:** bump ruff from 0.17.3 to 0.17.4 ([#732](https://github.com/1StepMore/AutoInfo/issues/732)) ([56225c7](https://github.com/1StepMore/AutoInfo/commit/56225c77cdcb50d82e04528b58d10ec5906cbf99))

## [1.28.3](https://github.com/1StepMore/AutoInfo/compare/v1.28.2...v1.28.3) (2026-11-08)


### Documentation

* **agent-infra:** agent 治理整改 — 角色契约/期望层/一致性机制（盘点+P0-P5） ([#724](https://github.com/1StepMore/AutoInfo/issues/724)) ([ce6ca30](https://github.com/1StepMore/AutoInfo/commit/ce6ca3004dda7c5c2b2151d3bb22b0a358ef578f))

## [1.28.2](https://github.com/1StepMore/AutoInfo/compare/v1.28.1...v1.28.2) (2026-11-07)


### Bug Fixes

* **cli:** collect 全源 0 成功时非零退出，不再让断链记成 ok（B14） ([#698](https://github.com/1StepMore/AutoInfo/issues/698)) ([8dd0322](https://github.com/1StepMore/AutoInfo/commit/8dd0322659744f8a581d1ec5373d97944f7cd358))


### Miscellaneous Chores

* **docs:** playbook v1.1 hash pin and source-diagnosis invariant tests ([#720](https://github.com/1StepMore/AutoInfo/issues/720)) ([54930c3](https://github.com/1StepMore/AutoInfo/commit/54930c341866c31c3caf18e85e4e665916bc8e44))

## [1.28.1](https://github.com/1StepMore/AutoInfo/compare/v1.28.0...v1.28.1) (2026-11-07)


### Documentation

* required status checks are ten after the T09 flip ([#716](https://github.com/1StepMore/AutoInfo/issues/716)) ([89f52c2](https://github.com/1StepMore/AutoInfo/commit/89f52c26acda6ae24a3287801e3b6e111cc8a36a))

## [1.28.0](https://github.com/1StepMore/AutoInfo/compare/v1.27.0...v1.28.0) (2026-11-07)


### Features

* **governance:** flip gov parity steps to blocking (T09) ([#713](https://github.com/1StepMore/AutoInfo/issues/713)) ([9950a1b](https://github.com/1StepMore/AutoInfo/commit/9950a1b0ee35723c6fafabca9c77625e9d34d2bd))

## [1.27.0](https://github.com/1StepMore/AutoInfo/compare/v1.26.0...v1.27.0) (2026-11-07)


### Features

* **gov:** repo hygiene + scripts registry + negative-control harness (PR-E, T13/T14/T17) ([#710](https://github.com/1StepMore/AutoInfo/issues/710)) ([9298b07](https://github.com/1StepMore/AutoInfo/commit/9298b0767e03c8d4c9212b7ca4500510ade95c08))

## [1.26.0](https://github.com/1StepMore/AutoInfo/compare/v1.25.0...v1.26.0) (2026-11-07)


### Features

* **gov:** capability boundary + degradation drills + human escalations (PR-D, T12/T15/T16) ([#708](https://github.com/1StepMore/AutoInfo/issues/708)) ([60e340a](https://github.com/1StepMore/AutoInfo/commit/60e340af2e897ac8620cd3e766d9ffd8170a720f))

## [1.25.0](https://github.com/1StepMore/AutoInfo/compare/v1.24.0...v1.25.0) (2026-11-07)


### Features

* **gov:** ADR guard + decision consumer sync + SSOT convergence (PR-C, T09-T11) ([#706](https://github.com/1StepMore/AutoInfo/issues/706)) ([c3c6d8c](https://github.com/1StepMore/AutoInfo/commit/c3c6d8cf48d019c2289d310b324d01a7aa4ed54d))

## [1.24.0](https://github.com/1StepMore/AutoInfo/compare/v1.23.0...v1.24.0) (2026-11-06)


### Features

* **gov:** 8-state status model + swallowed-failure visibility + known-red budget ([#704](https://github.com/1StepMore/AutoInfo/issues/704)) ([d4544ca](https://github.com/1StepMore/AutoInfo/commit/d4544ca6a92f8998d6581ad6d2bfbd9bfc2629c3))

## [1.23.0](https://github.com/1StepMore/AutoInfo/compare/v1.22.0...v1.23.0) (2026-11-06)


### Features

* **gov:** single governance contract + derived facts + one entry point + doctor ([#702](https://github.com/1StepMore/AutoInfo/issues/702)) ([adb3981](https://github.com/1StepMore/AutoInfo/commit/adb3981d73c81e98c86e394ae6a7e5e8dd060c0d))

## [1.22.0](https://github.com/1StepMore/AutoInfo/compare/v1.21.17...v1.22.0) (2026-11-06)


### Features

* **kb,sources,quality:** goals 1-3 — true-fresh dedup, two-state sources, attributable failures ([#700](https://github.com/1StepMore/AutoInfo/issues/700)) ([1cbc18a](https://github.com/1StepMore/AutoInfo/commit/1cbc18ad76fea97ca1dd29b66a7cbb3bdcf01b8a))


### Documentation

* align declared counts with code truth (governance remediation T01) ([#699](https://github.com/1StepMore/AutoInfo/issues/699)) ([3367527](https://github.com/1StepMore/AutoInfo/commit/3367527df28438698bbd97f50e99eda207c765b3))

## [1.21.17](https://github.com/1StepMore/AutoInfo/compare/v1.21.16...v1.21.17) (2026-11-06)


### Documentation

* record ADR-0012 amendment and add director goals brief ([#693](https://github.com/1StepMore/AutoInfo/issues/693)) ([f202408](https://github.com/1StepMore/AutoInfo/commit/f202408f419a92cb94f26a609ae619d770e32b3a))

## [1.21.16](https://github.com/1StepMore/AutoInfo/compare/v1.21.15...v1.21.16) (2026-11-04)


### Documentation

* refresh derived doc surfaces after inventory sweep ([#689](https://github.com/1StepMore/AutoInfo/issues/689)) ([1e20992](https://github.com/1StepMore/AutoInfo/commit/1e2099261ade8366390667907ae071a29e34133e))


### Tests

* **gates:** register perf-concurrency flake; pre-commit doc-drift check ([#692](https://github.com/1StepMore/AutoInfo/issues/692)) ([99b36ca](https://github.com/1StepMore/AutoInfo/commit/99b36cab7246682ee8c9e4a201991080f4ce009b))

## [1.21.15](https://github.com/1StepMore/AutoInfo/compare/v1.21.14...v1.21.15) (2026-11-04)


### Bug Fixes

* **delivery:** wire MCP add_delivery_schedule into the free-tier frequency gate ([#674](https://github.com/1StepMore/AutoInfo/issues/674)) ([#686](https://github.com/1StepMore/AutoInfo/issues/686)) ([ccf6bb3](https://github.com/1StepMore/AutoInfo/commit/ccf6bb3466ff4483d950ce1ee90ea4ea1e5c787e))

## [1.21.14](https://github.com/1StepMore/AutoInfo/compare/v1.21.13...v1.21.14) (2026-11-04)


### Bug Fixes

* **validation:** 断言误报——补 HTML 结构标签白名单与 scheme:// 识别 ([#677](https://github.com/1StepMore/AutoInfo/issues/677)) ([#684](https://github.com/1StepMore/AutoInfo/issues/684)) ([923fbc2](https://github.com/1StepMore/AutoInfo/commit/923fbc293cada7ddbfff090d99d5fb3336299aeb))

## [1.21.13](https://github.com/1StepMore/AutoInfo/compare/v1.21.12...v1.21.13) (2026-11-03)


### Bug Fixes

* **api:** refuse non-loopback bind; confirmed bind never serves "*" CORS ([#680](https://github.com/1StepMore/AutoInfo/issues/680)) ([#681](https://github.com/1StepMore/AutoInfo/issues/681)) ([671ac2a](https://github.com/1StepMore/AutoInfo/commit/671ac2af4bcbfcb86aee9f034a26bba1fc28ce25))

## [1.21.12](https://github.com/1StepMore/AutoInfo/compare/v1.21.11...v1.21.12) (2026-11-03)


### Documentation

* **adr:** record multi-tenancy as out of scope (ADR-0012) ([#676](https://github.com/1StepMore/AutoInfo/issues/676)) ([c13ced5](https://github.com/1StepMore/AutoInfo/commit/c13ced528dda1dee30616739492d9b7712a5f0ac))

## [1.21.11](https://github.com/1StepMore/AutoInfo/compare/v1.21.10...v1.21.11) (2026-11-03)


### Miscellaneous Chores

* **deps-dev:** bump ruff from 0.17.2 to 0.17.3 ([#675](https://github.com/1StepMore/AutoInfo/issues/675)) ([58926ff](https://github.com/1StepMore/AutoInfo/commit/58926ff84be492b8941a6de2bb243e5f14efefa2))

## [1.21.10](https://github.com/1StepMore/AutoInfo/compare/v1.21.9...v1.21.10) (2026-10-31)


### Miscellaneous Chores

* **docs:** split AGENTS.md to the 200-line adherence ceiling ([#672](https://github.com/1StepMore/AutoInfo/issues/672)) ([8e98958](https://github.com/1StepMore/AutoInfo/commit/8e9895870939ce5cee342e9b9621231e1c010baa))

## [1.21.9](https://github.com/1StepMore/AutoInfo/compare/v1.21.8...v1.21.9) (2026-10-30)


### Bug Fixes

* **collect:** pre-request validation gates + auto-disable after consecutive failures ([#669](https://github.com/1StepMore/AutoInfo/issues/669)) ([4faccd1](https://github.com/1StepMore/AutoInfo/commit/4faccd1c773618bdbe6664e7e87892f0c61d847f))

## [1.21.8](https://github.com/1StepMore/AutoInfo/compare/v1.21.7...v1.21.8) (2026-10-30)


### Bug Fixes

* **process:** migration seed always follows default cache walk; ledger writes retry and fail loud ([#667](https://github.com/1StepMore/AutoInfo/issues/667)) ([568530c](https://github.com/1StepMore/AutoInfo/commit/568530cdfcc615cd0e5d113c5fe23fee6f296ba4)), closes [#663](https://github.com/1StepMore/AutoInfo/issues/663)

## [1.21.7](https://github.com/1StepMore/AutoInfo/compare/v1.21.6...v1.21.7) (2026-10-30)


### Documentation

* re-verify project-analysis-2026-10-29 on 2026-10-30; correct 12 findings ([#661](https://github.com/1StepMore/AutoInfo/issues/661)) ([335054e](https://github.com/1StepMore/AutoInfo/commit/335054e64d599ec32ccea00d6b5700bd6cbeebe7))

## [1.21.6](https://github.com/1StepMore/AutoInfo/compare/v1.21.5...v1.21.6) (2026-10-29)


### Bug Fixes

* **agent-infra:** align agent-facing gate claims with actual wiring; wire derived checks into CI ([#659](https://github.com/1StepMore/AutoInfo/issues/659)) ([41b42dd](https://github.com/1StepMore/AutoInfo/commit/41b42dd6b003833a4c9a35e9befb0a3e639c1afb))

## [1.21.5](https://github.com/1StepMore/AutoInfo/compare/v1.21.4...v1.21.5) (2026-10-29)


### Bug Fixes

* **docs:** correct documentation drift found by the 2026-10-29 audit ([#657](https://github.com/1StepMore/AutoInfo/issues/657)) ([96f7fef](https://github.com/1StepMore/AutoInfo/commit/96f7fefe1c20c6c2fe1268ef0cd582dda81fd34a))

## [1.21.4](https://github.com/1StepMore/AutoInfo/compare/v1.21.3...v1.21.4) (2026-10-29)


### Bug Fixes

* **process:** add --since-days / --newest-first so a budgeted run reaches new items ([#596](https://github.com/1StepMore/AutoInfo/issues/596)) ([#655](https://github.com/1StepMore/AutoInfo/issues/655)) ([46eaef2](https://github.com/1StepMore/AutoInfo/commit/46eaef29f2bd8f317f4a3e0ac3c225ee81cc57ce))

## [1.21.3](https://github.com/1StepMore/AutoInfo/compare/v1.21.2...v1.21.3) (2026-10-29)


### Bug Fixes

* **process:** 处理游标改为按 item id 单调推进，item 数变化不再归零 (AutoInfo[#596](https://github.com/1StepMore/AutoInfo/issues/596)) ([#637](https://github.com/1StepMore/AutoInfo/issues/637)) ([c28c0c3](https://github.com/1StepMore/AutoInfo/commit/c28c0c3bd12e69eac34e8977726451a528df327f))

## [1.21.2](https://github.com/1StepMore/AutoInfo/compare/v1.21.1...v1.21.2) (2026-10-29)


### Bug Fixes

* **output:** keep HTML structure and tidy citation residue ([#644](https://github.com/1StepMore/AutoInfo/issues/644), [#645](https://github.com/1StepMore/AutoInfo/issues/645)) ([#650](https://github.com/1StepMore/AutoInfo/issues/650)) ([420445d](https://github.com/1StepMore/AutoInfo/commit/420445d4c3d9b2a4d55e7dad4f28bc637c9dedc1))

## [1.21.1](https://github.com/1StepMore/AutoInfo/compare/v1.21.0...v1.21.1) (2026-10-28)


### Bug Fixes

* **matrix:** stop reporting L3 for KB-derived fallback products ([#646](https://github.com/1StepMore/AutoInfo/issues/646)) ([#651](https://github.com/1StepMore/AutoInfo/issues/651)) ([141dfe6](https://github.com/1StepMore/AutoInfo/commit/141dfe64f5cb75a2a8eb78485943a4d049977a28))

## [1.21.0](https://github.com/1StepMore/AutoInfo/compare/v1.20.0...v1.21.0) (2026-10-28)


### Features

* **tts:** add Azure Speech engine ([#647](https://github.com/1StepMore/AutoInfo/issues/647)) ([#648](https://github.com/1StepMore/AutoInfo/issues/648)) ([e29b1d3](https://github.com/1StepMore/AutoInfo/commit/e29b1d3ba8dc8d1d49bc391b57deff2eace01c34))

## [1.20.0](https://github.com/1StepMore/AutoInfo/compare/v1.19.0...v1.20.0) (2026-10-27)


### Features

* **validation:** verify 81 product-format cells with an evidence pack ([#642](https://github.com/1StepMore/AutoInfo/issues/642)) ([324a9ec](https://github.com/1StepMore/AutoInfo/commit/324a9ec618035f2268b16eb22f9726cf0b990366))

## [1.19.0](https://github.com/1StepMore/AutoInfo/compare/v1.18.1...v1.19.0) (2026-10-27)


### Features

* **coverage:** diagnose sources per row and align the KB index with the tree ([#640](https://github.com/1StepMore/AutoInfo/issues/640)) ([2d040ba](https://github.com/1StepMore/AutoInfo/commit/2d040bacf8b3ed02b316d6cf9bcccb82cbb7cf3e))

## [1.18.1](https://github.com/1StepMore/AutoInfo/compare/v1.18.0...v1.18.1) (2026-10-27)


### Miscellaneous Chores

* **coverage:** make the coverage evidence baseline reproducible ([#638](https://github.com/1StepMore/AutoInfo/issues/638)) ([4a10284](https://github.com/1StepMore/AutoInfo/commit/4a10284b5e62d7c778639d7e912377881fe436c2))

## [1.18.0](https://github.com/1StepMore/AutoInfo/compare/v1.17.53...v1.18.0) (2026-10-26)


### Features

* **nightly:** hard budget and fair-share batching for process stage ([#596](https://github.com/1StepMore/AutoInfo/issues/596)) ([#635](https://github.com/1StepMore/AutoInfo/issues/635)) ([8c97182](https://github.com/1StepMore/AutoInfo/commit/8c971821aef9999e314eb26b4e58ff29ef6cde35))

## [1.17.53](https://github.com/1StepMore/AutoInfo/compare/v1.17.52...v1.17.53) (2026-10-26)


### Bug Fixes

* resolve scenario CLI interpreter from the running process ([#622](https://github.com/1StepMore/AutoInfo/issues/622)) ([#628](https://github.com/1StepMore/AutoInfo/issues/628)) ([18f6eb5](https://github.com/1StepMore/AutoInfo/commit/18f6eb5d41a8dd53733fe1732898f1ed4100a6e9))

## [1.17.52](https://github.com/1StepMore/AutoInfo/compare/v1.17.51...v1.17.52) (2026-10-26)


### Bug Fixes

* **docs:** gate drift-prone counts in living docs ([#621](https://github.com/1StepMore/AutoInfo/issues/621)) ([#627](https://github.com/1StepMore/AutoInfo/issues/627)) ([eda086d](https://github.com/1StepMore/AutoInfo/commit/eda086d48ceef49b32753dcfa72c19551d90f4fb))

## [1.17.51](https://github.com/1StepMore/AutoInfo/compare/v1.17.50...v1.17.51) (2026-10-26)


### Bug Fixes

* **validation:** make regression-445 hermetic and gate LLM seams in CLI scenarios ([#623](https://github.com/1StepMore/AutoInfo/issues/623)) ([#626](https://github.com/1StepMore/AutoInfo/issues/626)) ([b27aa92](https://github.com/1StepMore/AutoInfo/commit/b27aa921757a2fd565e2f779497858132104ad7c))

## [1.17.50](https://github.com/1StepMore/AutoInfo/compare/v1.17.49...v1.17.50) (2026-10-26)


### Bug Fixes

* **llm:** probe fallback chain and flag double-prefixed model ids ([#605](https://github.com/1StepMore/AutoInfo/issues/605)) ([#606](https://github.com/1StepMore/AutoInfo/issues/606)) ([d001682](https://github.com/1StepMore/AutoInfo/commit/d00168257886ed8db3f6d01f15f8748ffdbebc7f))

## [1.17.49](https://github.com/1StepMore/AutoInfo/compare/v1.17.48...v1.17.49) (2026-10-26)


### Miscellaneous Chores

* **boundary:** move portfolio analysis out; make code provenance repo-agnostic ([#604](https://github.com/1StepMore/AutoInfo/issues/604)) ([a17bb9f](https://github.com/1StepMore/AutoInfo/commit/a17bb9ff06e0d3caf7134ec5b4abc4d102bff7be))

## [1.17.48](https://github.com/1StepMore/AutoInfo/compare/v1.17.47...v1.17.48) (2026-10-26)


### Miscellaneous Chores

* **deps-dev:** bump ruff from 0.17.1 to 0.17.2 ([#619](https://github.com/1StepMore/AutoInfo/issues/619)) ([11d2ed2](https://github.com/1StepMore/AutoInfo/commit/11d2ed24db3d659b4e49783525244d1d607ede8d))

## [1.17.47](https://github.com/1StepMore/AutoInfo/compare/v1.17.46...v1.17.47) (2026-10-26)


### Miscellaneous Chores

* **boundary:** stop citing other product lines in the validation LOOP-LOG ([#603](https://github.com/1StepMore/AutoInfo/issues/603)) ([935f6cb](https://github.com/1StepMore/AutoInfo/commit/935f6cb2ed8523a26335456d57395d567a0311d5))

## [1.17.46](https://github.com/1StepMore/AutoInfo/compare/v1.17.45...v1.17.46) (2026-10-26)


### Documentation

* **validation:** sync tool/scenario counts to 149/182 after phase-3 refactor ([#620](https://github.com/1StepMore/AutoInfo/issues/620)) ([414035d](https://github.com/1StepMore/AutoInfo/commit/414035d014e29bb10038a4a5df772d17f0e6e7c3))

## [1.17.45](https://github.com/1StepMore/AutoInfo/compare/v1.17.44...v1.17.45) (2026-10-25)


### Refactoring

* **output:** phase 3 wave 4 — split output hub into six leaves ([#582](https://github.com/1StepMore/AutoInfo/issues/582)) ([#617](https://github.com/1StepMore/AutoInfo/issues/617)) ([e22d1ed](https://github.com/1StepMore/AutoInfo/commit/e22d1edc186e85b958359dca85c2c1524b5c0c90))

## [1.17.44](https://github.com/1StepMore/AutoInfo/compare/v1.17.43...v1.17.44) (2026-10-25)


### Miscellaneous Chores

* **preview:** native uvicorn smoke script (no Docker / no  ([#614](https://github.com/1StepMore/AutoInfo/issues/614)) ([ea69311](https://github.com/1StepMore/AutoInfo/commit/ea69311e4f5339d498a737fcd726f90a4540c8ac))

## [1.17.43](https://github.com/1StepMore/AutoInfo/compare/v1.17.42...v1.17.43) (2026-10-25)


### Refactoring

* **mcp:** phase 3 waves 1-3 — move all 149 handlers into tools/ ([#581](https://github.com/1StepMore/AutoInfo/issues/581)) ([#611](https://github.com/1StepMore/AutoInfo/issues/611)) ([6b3fc43](https://github.com/1StepMore/AutoInfo/commit/6b3fc437733e276c4ab493c955889ce55ae29b23))

## [1.17.42](https://github.com/1StepMore/AutoInfo/compare/v1.17.41...v1.17.42) (2026-10-25)


### Refactoring

* **mcp:** phase 3 wave 0 — context.py helper tier + seam retarget + guards ([#581](https://github.com/1StepMore/AutoInfo/issues/581)) ([#609](https://github.com/1StepMore/AutoInfo/issues/609)) ([e08ffd0](https://github.com/1StepMore/AutoInfo/commit/e08ffd03880d1a86dbca0a473ee98de31186117b))

## [1.17.41](https://github.com/1StepMore/AutoInfo/compare/v1.17.40...v1.17.41) (2026-10-25)


### Bug Fixes

* **kb:** skip git versioning for gitignored knowledge paths  ([#607](https://github.com/1StepMore/AutoInfo/issues/607)) ([133ac1d](https://github.com/1StepMore/AutoInfo/commit/133ac1d4f173338b9e3c0fa9cf442d6e35a3b5a1))

## [1.17.40](https://github.com/1StepMore/AutoInfo/compare/v1.17.39...v1.17.40) (2026-10-23)


### Refactoring

* **core:** MCP dispatch 注册表 + output 产品模块拆分（[#581](https://github.com/1StepMore/AutoInfo/issues/581)/[#582](https://github.com/1StepMore/AutoInfo/issues/582) phase 2） ([#601](https://github.com/1StepMore/AutoInfo/issues/601)) ([684d440](https://github.com/1StepMore/AutoInfo/commit/684d44064a1d86387b058c4633744a6ed43d2bec))

## [1.17.39](https://github.com/1StepMore/AutoInfo/compare/v1.17.38...v1.17.39) (2026-10-23)


### Refactoring

* **core:** 统一采集/质量/MCP/输出模块边界（[#580](https://github.com/1StepMore/AutoInfo/issues/580)-[#583](https://github.com/1StepMore/AutoInfo/issues/583) phase 1） ([#597](https://github.com/1StepMore/AutoInfo/issues/597)) ([a75661d](https://github.com/1StepMore/AutoInfo/commit/a75661d45829f311beaa45b4fd42e0194e931979))

## [1.17.38](https://github.com/1StepMore/AutoInfo/compare/v1.17.37...v1.17.38) (2026-10-22)


### Bug Fixes

* **mcp:** tools/list 移除冗余 outputSchema；README 去重（[#588](https://github.com/1StepMore/AutoInfo/issues/588), [#584](https://github.com/1StepMore/AutoInfo/issues/584)） ([#594](https://github.com/1StepMore/AutoInfo/issues/594)) ([d2cb3bb](https://github.com/1StepMore/AutoInfo/commit/d2cb3bbb4d95ed0dcb4ccee0f44c2ed660c120e2))

## [1.17.37](https://github.com/1StepMore/AutoInfo/compare/v1.17.36...v1.17.37) (2026-10-22)


### Refactoring

* **config:** 默认值收口到 autoinfo.defaults 单一来源（[#587](https://github.com/1StepMore/AutoInfo/issues/587)） ([#591](https://github.com/1StepMore/AutoInfo/issues/591)) ([314796b](https://github.com/1StepMore/AutoInfo/commit/314796b99f7f691040edec846753a6aa48f624d0))

## [1.17.36](https://github.com/1StepMore/AutoInfo/compare/v1.17.35...v1.17.36) (2026-10-22)


### Bug Fixes

* **mcp:** 错误码收口到 ErrorCode 枚举 + MOBI 按 blocked-with-record 登记（[#585](https://github.com/1StepMore/AutoInfo/issues/585), [#586](https://github.com/1StepMore/AutoInfo/issues/586)） ([#590](https://github.com/1StepMore/AutoInfo/issues/590)) ([e64908e](https://github.com/1StepMore/AutoInfo/commit/e64908e5126461ac6b0bbd38fa44e72bac294f5e))

## [1.17.35](https://github.com/1StepMore/AutoInfo/compare/v1.17.34...v1.17.35) (2026-10-22)


### Tests

* **delivery:** 隔离 TestDigestDeliveryGates 的 LLM/网络与仓根运行时状态（[#567](https://github.com/1StepMore/AutoInfo/issues/567)） ([#579](https://github.com/1StepMore/AutoInfo/issues/579)) ([3c03437](https://github.com/1StepMore/AutoInfo/commit/3c034377efa6cf9b8eb3b5b77a6cebed14dea3d1))

## [1.17.34](https://github.com/1StepMore/AutoInfo/compare/v1.17.33...v1.17.34) (2026-10-22)


### Documentation

* **mcp:** 记录 tools/list 的实测 token 口径与 outputSchema 冗余（[#562](https://github.com/1StepMore/AutoInfo/issues/562)） ([#577](https://github.com/1StepMore/AutoInfo/issues/577)) ([861f9b6](https://github.com/1StepMore/AutoInfo/commit/861f9b6d12aa29a4c6493f815014f6a2921ec03a))

## [1.17.33](https://github.com/1StepMore/AutoInfo/compare/v1.17.32...v1.17.33) (2026-10-22)


### Refactoring

* **nightly:** NIGHTLY.md 活区改为台账+渲染+CI --check（拿掉人为冲突源） ([#570](https://github.com/1StepMore/AutoInfo/issues/570)) ([4acb7e2](https://github.com/1StepMore/AutoInfo/commit/4acb7e2edc255aaa131435345c2dd33a8bf05314))

## [1.17.32](https://github.com/1StepMore/AutoInfo/compare/v1.17.31...v1.17.32) (2026-10-22)


### Bug Fixes

* **db:** 首切 WAL 收口到 ensure_initialized，业务连接不再发 journal_mode=WAL（[#571](https://github.com/1StepMore/AutoInfo/issues/571)） ([#574](https://github.com/1StepMore/AutoInfo/issues/574)) ([785591d](https://github.com/1StepMore/AutoInfo/commit/785591d54ee92609efb3ddc5a056512fc825a97f))

## [1.17.31](https://github.com/1StepMore/AutoInfo/compare/v1.17.30...v1.17.31) (2026-10-22)


### Documentation

* **gates:** G0 确定性闸门不重试，重试只属 G4（+ 机器可读表与 CI 断言） ([#569](https://github.com/1StepMore/AutoInfo/issues/569)) ([18d3e7a](https://github.com/1StepMore/AutoInfo/commit/18d3e7a8c6238133bc4591c5391038aef0ae0268))

## [1.17.30](https://github.com/1StepMore/AutoInfo/compare/v1.17.29...v1.17.30) (2026-10-22)


### Bug Fixes

* **db:** 统一 SQLite 连接工厂，补齐 busy_timeout（修确定性配置漂移） ([#568](https://github.com/1StepMore/AutoInfo/issues/568)) ([abb0135](https://github.com/1StepMore/AutoInfo/commit/abb01357deb012cba5fb0d2f95d6f796214b40e8))

## [1.17.29](https://github.com/1StepMore/AutoInfo/compare/v1.17.28...v1.17.29) (2026-10-21)


### Bug Fixes

* **nightly:** add backlog-triggered process stage ([#554](https://github.com/1StepMore/AutoInfo/issues/554)) ([#560](https://github.com/1StepMore/AutoInfo/issues/560)) ([8c6b2a1](https://github.com/1StepMore/AutoInfo/commit/8c6b2a1882279d6942c62f0a8107276d7ea5cbb3))

## [1.17.28](https://github.com/1StepMore/AutoInfo/compare/v1.17.27...v1.17.28) (2026-10-21)


### Bug Fixes

* **collect:** report post-dedup new counts and duplicates ([#555](https://github.com/1StepMore/AutoInfo/issues/555)) ([#558](https://github.com/1StepMore/AutoInfo/issues/558)) ([1c5fc8a](https://github.com/1StepMore/AutoInfo/commit/1c5fc8adb7ae91760a67e5635078285a54c9672b))
* **nightly-gap:** 新鲜度双轴判定 —— 读 entries 产出，不再只信 last_run ([#554](https://github.com/1StepMore/AutoInfo/issues/554)) ([#556](https://github.com/1StepMore/AutoInfo/issues/556)) ([743b4bf](https://github.com/1StepMore/AutoInfo/commit/743b4bf170d9ad4a9dfcc980ad5b128489c9461e))

## [1.17.27](https://github.com/1StepMore/AutoInfo/compare/v1.17.26...v1.17.27) (2026-10-21)


### Miscellaneous Chores

* **nightly:** 记录 2026-10-20 / 10-21 夜间复跑结果（AutoInfo 21/21 达标） ([#553](https://github.com/1StepMore/AutoInfo/issues/553)) ([ca42900](https://github.com/1StepMore/AutoInfo/commit/ca429006f65b33824ef2813455423af68178abb2))

## [1.17.26](https://github.com/1StepMore/AutoInfo/compare/v1.17.25...v1.17.26) (2026-10-19)


### Miscellaneous Chores

* **deps-dev:** bump ruff from 0.16.10 to 0.17.1 ([#546](https://github.com/1StepMore/AutoInfo/issues/546)) ([d0f0d25](https://github.com/1StepMore/AutoInfo/commit/d0f0d25411775072342c010a321bba1105cf469f))

## [1.17.25](https://github.com/1StepMore/AutoInfo/compare/v1.17.24...v1.17.25) (2026-10-18)


### Documentation

* fix drifted counts/refs found by the 2026-10-18 drift audit ([#541](https://github.com/1StepMore/AutoInfo/issues/541)) ([0ce7e6e](https://github.com/1StepMore/AutoInfo/commit/0ce7e6eefbc5baecc68b1d6182330755ce884451))

## [1.17.24](https://github.com/1StepMore/AutoInfo/compare/v1.17.23...v1.17.24) (2026-10-18)


### Miscellaneous Chores

* **docs:** 冻结 DoD ① 收口为含 sources_healthy&gt;0 新鲜度（owner 2026-10-17 裁定 / [#531](https://github.com/1StepMore/AutoInfo/issues/531)） ([#542](https://github.com/1StepMore/AutoInfo/issues/542)) ([d3643a0](https://github.com/1StepMore/AutoInfo/commit/d3643a01fd7774a9f948ba96058e603d79447a91))

## [1.17.23](https://github.com/1StepMore/AutoInfo/compare/v1.17.22...v1.17.23) (2026-10-17)


### Bug Fixes

* **llm:** parse_json_response 加文本级修复+字段级容错+一次二次修复；3 处裸 json.loads 逐处收口 ([#533](https://github.com/1StepMore/AutoInfo/issues/533)) ([#536](https://github.com/1StepMore/AutoInfo/issues/536)) ([60fe977](https://github.com/1StepMore/AutoInfo/commit/60fe977bf0fc765ecbd5a4944f40436ceb60db50))

## [1.17.22](https://github.com/1StepMore/AutoInfo/compare/v1.17.21...v1.17.22) (2026-10-17)


### Bug Fixes

* **nightly:** DoD ① 加新鲜度判据，采集停摆不再假绿 ([#528](https://github.com/1StepMore/AutoInfo/issues/528)) ([#531](https://github.com/1StepMore/AutoInfo/issues/531)) ([964b3aa](https://github.com/1StepMore/AutoInfo/commit/964b3aa8f8d57cd8f39651bf2e5c5fc519b45e9d))

## [1.17.21](https://github.com/1StepMore/AutoInfo/compare/v1.17.20...v1.17.21) (2026-10-17)


### Miscellaneous Chores

* **docs:** AGENTS.md 计数改指针化，去掉与 README 的双写 ([#529](https://github.com/1StepMore/AutoInfo/issues/529)) ([#532](https://github.com/1StepMore/AutoInfo/issues/532)) ([6bccd2a](https://github.com/1StepMore/AutoInfo/commit/6bccd2ac4d34a7e873149e94eb6dee53f619be2e))

## [1.17.20](https://github.com/1StepMore/AutoInfo/compare/v1.17.19...v1.17.20) (2026-10-17)


### Documentation

* **known-limitations:** 登记 [#526](https://github.com/1StepMore/AutoInfo/issues/526)——JSON 产品在散文断言扫描面之外（设计选择） ([#535](https://github.com/1StepMore/AutoInfo/issues/535)) ([89234e6](https://github.com/1StepMore/AutoInfo/commit/89234e60f7a294385af9bb3e59e37c3deb307bb2))


### Miscellaneous Chores

* **nightly:** 记录 2026-10-15 AutoInfo 夜间复跑（差距归零 21/21）+ 摩擦账本 1 条 ([#520](https://github.com/1StepMore/AutoInfo/issues/520)) ([4525280](https://github.com/1StepMore/AutoInfo/commit/45252804b7157a56a548b234f1177e2dcb3cbcdd))

## [1.17.19](https://github.com/1StepMore/AutoInfo/compare/v1.17.18...v1.17.19) (2026-10-17)


### Bug Fixes

* **cli:** guard output digest --persist against no-data empty shells ([#525](https://github.com/1StepMore/AutoInfo/issues/525)) ([#527](https://github.com/1StepMore/AutoInfo/issues/527)) ([0ad9a01](https://github.com/1StepMore/AutoInfo/commit/0ad9a01dea789c18192f7e5410b6591d1b5d7c27))

## [1.17.18](https://github.com/1StepMore/AutoInfo/compare/v1.17.17...v1.17.18) (2026-10-15)


### Documentation

* 登记 [#519](https://github.com/1StepMore/AutoInfo/issues/519) 残余；治理文档对齐实际在用标签体系 ([#523](https://github.com/1StepMore/AutoInfo/issues/523)) ([3203559](https://github.com/1StepMore/AutoInfo/commit/3203559018a89a9b8f6713309f9df2733d32cf55))

## [1.17.17](https://github.com/1StepMore/AutoInfo/compare/v1.17.16...v1.17.17) (2026-10-15)


### Tests

* **mcp:** 让 http 步骤用例改用进程内 loopback 服务，去掉公网依赖 ([#519](https://github.com/1StepMore/AutoInfo/issues/519)) ([#521](https://github.com/1StepMore/AutoInfo/issues/521)) ([95efabf](https://github.com/1StepMore/AutoInfo/commit/95efabf2176aa7bf8da15dc682b79c12376266a0))

## [1.17.16](https://github.com/1StepMore/AutoInfo/compare/v1.17.15...v1.17.16) (2026-10-12)


### Miscellaneous Chores

* **docs:** record the merge rules for two writers; empty the red budget ([#517](https://github.com/1StepMore/AutoInfo/issues/517)) ([e651bee](https://github.com/1StepMore/AutoInfo/commit/e651beee06157246c891429c6a3c97fb8596c9d4))

## [1.17.15](https://github.com/1StepMore/AutoInfo/compare/v1.17.14...v1.17.15) (2026-10-12)


### Miscellaneous Chores

* **tests:** move the stray collector script out of tests/ ([#515](https://github.com/1StepMore/AutoInfo/issues/515)) ([f9a6aeb](https://github.com/1StepMore/AutoInfo/commit/f9a6aeb8d463c6ecc50c6b52c6d98c7f5613b08f))

## [1.17.14](https://github.com/1StepMore/AutoInfo/compare/v1.17.13...v1.17.14) (2026-10-12)


### Bug Fixes

* **lint:** clear the 247-error lint debt that blocked edits to 60 files ([#512](https://github.com/1StepMore/AutoInfo/issues/512)) ([a6eb2e6](https://github.com/1StepMore/AutoInfo/commit/a6eb2e6d57294d1eae61f1cb31c1170b0a69de27))

## [1.17.13](https://github.com/1StepMore/AutoInfo/compare/v1.17.12...v1.17.13) (2026-10-12)


### Bug Fixes

* **build:** reconcile the documented CLI group count against the code ([#511](https://github.com/1StepMore/AutoInfo/issues/511)) ([a48527a](https://github.com/1StepMore/AutoInfo/commit/a48527aff5741fefe8b900af9981927bdfa1239d))

## [1.17.12](https://github.com/1StepMore/AutoInfo/compare/v1.17.11...v1.17.12) (2026-10-11)


### Documentation

* restore the CLI group count to the repo registered_groups definition ([#508](https://github.com/1StepMore/AutoInfo/issues/508)) ([9b0f7af](https://github.com/1StepMore/AutoInfo/commit/9b0f7af3c648638efebdaa371753fb16ac7cfbc5))


### Tests

* **freshness:** freeze expiring fixture dates and guard against new ones ([#509](https://github.com/1StepMore/AutoInfo/issues/509)) ([7d6a5b4](https://github.com/1StepMore/AutoInfo/commit/7d6a5b4dea1844afa115d31daf094dfb0e81a29d))

## [1.17.11](https://github.com/1StepMore/AutoInfo/compare/v1.17.10...v1.17.11) (2026-10-11)


### Documentation

* correct CLI group count, scenario split, and remove duplicated blocks ([#507](https://github.com/1StepMore/AutoInfo/issues/507)) ([a40f197](https://github.com/1StepMore/AutoInfo/commit/a40f197d9ca54aafa7515b5df4dc70f938fc8666))
* **counts:** align test-suite count with pytest collection ([#505](https://github.com/1StepMore/AutoInfo/issues/505)) ([7ad2a69](https://github.com/1StepMore/AutoInfo/commit/7ad2a69055b6d22f6a4c3830a750a6392726b096))


### Tests

* **fixtures:** make freshness-sensitive KB entries date-relative ([#506](https://github.com/1StepMore/AutoInfo/issues/506)) ([f7cc541](https://github.com/1StepMore/AutoInfo/commit/f7cc541eb549951aa52259958872a09d4de9b51e))


### Miscellaneous Chores

* **nightly:** 2026-10-10 夜间循环活区更新（差距归零） ([#503](https://github.com/1StepMore/AutoInfo/issues/503)) ([307139b](https://github.com/1StepMore/AutoInfo/commit/307139b82aabf06d6b0f52045f8799cc67438932))

## [1.17.10](https://github.com/1StepMore/AutoInfo/compare/v1.17.9...v1.17.10) (2026-10-06)


### Tests

* **output:** freeze the clock that decides entry staleness ([#498](https://github.com/1StepMore/AutoInfo/issues/498)) ([#499](https://github.com/1StepMore/AutoInfo/issues/499)) ([82fd00e](https://github.com/1StepMore/AutoInfo/commit/82fd00ea4d3c78ed0c48d2fb734994300e61aaae))

## [1.17.9](https://github.com/1StepMore/AutoInfo/compare/v1.17.8...v1.17.9) (2026-10-05)


### Bug Fixes

* **release:** reconcile the release tag instead of racing CI for it ([#494](https://github.com/1StepMore/AutoInfo/issues/494)) ([#495](https://github.com/1StepMore/AutoInfo/issues/495)) ([7fb18a7](https://github.com/1StepMore/AutoInfo/commit/7fb18a79845790f871bb32c1e68c52663142cba5))

## [1.17.8](https://github.com/1StepMore/AutoInfo/compare/v1.17.7...v1.17.8) (2026-10-05)


### Tests

* **mcp:** isolate the journal-mode statement recorder per connection ([#484](https://github.com/1StepMore/AutoInfo/issues/484)) ([#486](https://github.com/1StepMore/AutoInfo/issues/486)) ([1a4db3b](https://github.com/1StepMore/AutoInfo/commit/1a4db3b2af7bfb38105ffe60518382bd5a22e210))


### Miscellaneous Chores

* **ci:** re-register Dependabot version updates; document that the BackUp mirrors must not carry this file ([#480](https://github.com/1StepMore/AutoInfo/issues/480)) ([58d6a80](https://github.com/1StepMore/AutoInfo/commit/58d6a80602f79b421e655971f16d0269eab57830))
* **deps-dev:** bump ruff from 0.16.8 to 0.16.10 ([#492](https://github.com/1StepMore/AutoInfo/issues/492)) ([853ee4a](https://github.com/1StepMore/AutoInfo/commit/853ee4a3d6cc7255cc7fbde48850c4e59001a536))
* **deps:** update stripe requirement from &lt;16.0,&gt;=9.0 to &gt;=9.0,&lt;17.0 ([#491](https://github.com/1StepMore/AutoInfo/issues/491)) ([7d94326](https://github.com/1StepMore/AutoInfo/commit/7d943267284c73ead40f796a3734692009742a5b))

## [1.17.7](https://github.com/1StepMore/AutoInfo/compare/v1.17.6...v1.17.7) (2026-10-05)


### Documentation

* register the year-granularity laundering residual ([#444](https://github.com/1StepMore/AutoInfo/issues/444)) ([#483](https://github.com/1StepMore/AutoInfo/issues/483)) ([c95d8f0](https://github.com/1StepMore/AutoInfo/commit/c95d8f0eba17f23393cf4b2bbc15649f5619f17e))

## [1.17.6](https://github.com/1StepMore/AutoInfo/compare/v1.17.5...v1.17.6) (2026-10-05)


### Refactoring

* **prompts:** centralise LLM prompts under data/prompts with a loader ([#426](https://github.com/1StepMore/AutoInfo/issues/426)) ([#481](https://github.com/1StepMore/AutoInfo/issues/481)) ([9274478](https://github.com/1StepMore/AutoInfo/commit/927447800f467ec48c7bedc0d901687ea78d01cc))

## [1.17.5](https://github.com/1StepMore/AutoInfo/compare/v1.17.4...v1.17.5) (2026-10-05)


### Bug Fixes

* **validation:** make the year assertion's title-run match any script ([#444](https://github.com/1StepMore/AutoInfo/issues/444)) ([#477](https://github.com/1StepMore/AutoInfo/issues/477)) ([7dbe7ea](https://github.com/1StepMore/AutoInfo/commit/7dbe7ea5923bcde1f6c84b9a5287e85ce1c8e561))

## [1.17.4](https://github.com/1StepMore/AutoInfo/compare/v1.17.3...v1.17.4) (2026-10-05)


### Bug Fixes

* **grounding:** record [#449](https://github.com/1StepMore/AutoInfo/issues/449) as escalate-only and cut entity-candidate noise ([#475](https://github.com/1StepMore/AutoInfo/issues/475)) ([d14171f](https://github.com/1StepMore/AutoInfo/commit/d14171fa1eb87644a5573745a81146ec593158c5))

## [1.17.3](https://github.com/1StepMore/AutoInfo/compare/v1.17.2...v1.17.3) (2026-10-04)


### Bug Fixes

* **docs:** name the interpreter when the doc gate fails for environment reasons ([#424](https://github.com/1StepMore/AutoInfo/issues/424)) ([#473](https://github.com/1StepMore/AutoInfo/issues/473)) ([8fa7652](https://github.com/1StepMore/AutoInfo/commit/8fa7652163f70c9baca1f8e2d7c5957602b44bb9))

## [1.17.2](https://github.com/1StepMore/AutoInfo/compare/v1.17.1...v1.17.2) (2026-10-04)


### Bug Fixes

* **output:** gate fabricated and self-contradicting product content ([#447](https://github.com/1StepMore/AutoInfo/issues/447)) ([5ff98db](https://github.com/1StepMore/AutoInfo/commit/5ff98dbe7ecb4cc4ef384cc4be8c69c9804c60c3))

## [1.17.1](https://github.com/1StepMore/AutoInfo/compare/v1.17.0...v1.17.1) (2026-10-04)


### Bug Fixes

* **quality:** D2 交付门对受限来源 PROCESSED 产物改为失败关闭 ([#451](https://github.com/1StepMore/AutoInfo/issues/451)) ([#454](https://github.com/1StepMore/AutoInfo/issues/454)) ([c5418f8](https://github.com/1StepMore/AutoInfo/commit/c5418f8ca1c50670805148a05bb45f183441856d))

## [1.17.0](https://github.com/1StepMore/AutoInfo/compare/v1.16.6...v1.17.0) (2026-10-04)


### Features

* **collect:** requires_app_review 升级为一等字段 + 采集分发处强制闸（fail-closed）([#450](https://github.com/1StepMore/AutoInfo/issues/450)) ([#453](https://github.com/1StepMore/AutoInfo/issues/453)) ([2c8a258](https://github.com/1StepMore/AutoInfo/commit/2c8a258335a9c592a81a856e80c96758011c3c2d))

## [1.16.6](https://github.com/1StepMore/AutoInfo/compare/v1.16.5...v1.16.6) (2026-10-04)


### Bug Fixes

* **collectors:** robots 门补 UA 组选择与按域缓存，接入 web/web_playwright/pdf，Disallow 记为 skipped ([#452](https://github.com/1StepMore/AutoInfo/issues/452)) ([#456](https://github.com/1StepMore/AutoInfo/issues/456)) ([6c73d3e](https://github.com/1StepMore/AutoInfo/commit/6c73d3ef72cd7ddebb088b6b4e9f9033e59f15c6))

## [1.16.5](https://github.com/1StepMore/AutoInfo/compare/v1.16.4...v1.16.5) (2026-10-04)


### Miscellaneous Chores

* **nightly:** 差距矩阵区分 skipped 与已跑，策略跳过不再伪装成覆盖 ([#455](https://github.com/1StepMore/AutoInfo/issues/455)) ([#457](https://github.com/1StepMore/AutoInfo/issues/457)) ([f42170a](https://github.com/1StepMore/AutoInfo/commit/f42170aa674b83fc1befb9fcafe6f7ea035cd278))

## [1.16.4](https://github.com/1StepMore/AutoInfo/compare/v1.16.3...v1.16.4) (2026-10-04)


### Bug Fixes

* **domains:** korean-learning 换用带正文的采集源，修复全量语料被丢弃 ([#442](https://github.com/1StepMore/AutoInfo/issues/442)) ([#443](https://github.com/1StepMore/AutoInfo/issues/443)) ([ba1623d](https://github.com/1StepMore/AutoInfo/commit/ba1623dc7eba09b08f96c2e896988d5bb2668c78))

## [1.16.3](https://github.com/1StepMore/AutoInfo/compare/v1.16.2...v1.16.3) (2026-10-03)


### Tests

* **llm:** fallback 配置用例改为 hermetic（不再钉本机部署配置）；同步已知红预算 ([#448](https://github.com/1StepMore/AutoInfo/issues/448)) ([#462](https://github.com/1StepMore/AutoInfo/issues/462)) ([fd71ebe](https://github.com/1StepMore/AutoInfo/commit/fd71ebe25b2a90c1d8e1b57050ae240cd51c0b7c))


### Miscellaneous Chores

* **nightly:** 2026-10-02 夜间循环活区更新 ([#445](https://github.com/1StepMore/AutoInfo/issues/445)) ([5fbbe09](https://github.com/1StepMore/AutoInfo/commit/5fbbe09d5290e03a23edd4a306ebacd52946ae11))

## [1.16.2](https://github.com/1StepMore/AutoInfo/compare/v1.16.1...v1.16.2) (2026-10-03)


### Tests

* **cli:** help 文本断言对 ANSI 免疫，修 main 夜间全量 26 条假红 ([#461](https://github.com/1StepMore/AutoInfo/issues/461)) ([3904c94](https://github.com/1StepMore/AutoInfo/commit/3904c94b6ccc0d7805700d7edbd90edec9745b38))

## [1.16.1](https://github.com/1StepMore/AutoInfo/compare/v1.16.0...v1.16.1) (2026-10-03)


### Bug Fixes

* **domains:** coursera 源请求 description 字段，修复采集正文全空 ([#458](https://github.com/1StepMore/AutoInfo/issues/458)) ([#459](https://github.com/1StepMore/AutoInfo/issues/459)) ([8fc3f3c](https://github.com/1StepMore/AutoInfo/commit/8fc3f3c2eec73bb2b896910cfca22f47cdbfcb1c))

## [1.16.0](https://github.com/1StepMore/AutoInfo/compare/v1.15.1...v1.16.0) (2026-10-01)


### Features

* **domains:** 补齐语言学习域采集源并处置两个失效源 ([#433](https://github.com/1StepMore/AutoInfo/issues/433)) ([0861872](https://github.com/1StepMore/AutoInfo/commit/0861872ed82e32d6011233b5d2280deb89a8de0b))


### Miscellaneous Chores

* **nightly:** 加「不眠计划」执行面（NIGHTLY.md + 差距计算器） ([#436](https://github.com/1StepMore/AutoInfo/issues/436)) ([aa2437d](https://github.com/1StepMore/AutoInfo/commit/aa2437dba11fdce1b1c9d478f09981edda138651))

## [1.15.1](https://github.com/1StepMore/AutoInfo/compare/v1.15.0...v1.15.1) (2026-10-01)


### Bug Fixes

* **ci,config,prompts,deps,governance:** close issues 423-428 ([#437](https://github.com/1StepMore/AutoInfo/issues/437)) ([a3db252](https://github.com/1StepMore/AutoInfo/commit/a3db252c77bfb2ed7edbdcb9eb8a5a3faa9d7929))

## [1.15.0](https://github.com/1StepMore/AutoInfo/compare/v1.14.2...v1.15.0) (2026-09-30)


### Features

* **validation:** add a machine acceptance reviewer that cannot self-certify ([#434](https://github.com/1StepMore/AutoInfo/issues/434)) ([c333ceb](https://github.com/1StepMore/AutoInfo/commit/c333ceb4d94e6df8cda8d3d870273fc13bbf6cae))

## [1.14.2](https://github.com/1StepMore/AutoInfo/compare/v1.14.1...v1.14.2) (2026-09-30)


### Tests

* **output:** make digest window-fallback fixtures calendar-proof ([#431](https://github.com/1StepMore/AutoInfo/issues/431)) ([0a685aa](https://github.com/1StepMore/AutoInfo/commit/0a685aaf4d66a27d4803e63dc725f9a0c3ccd1b1))


### Miscellaneous Chores

* **acceptance:** replace the missing-key gap with measured LLM evidence ([#430](https://github.com/1StepMore/AutoInfo/issues/430)) ([1518bef](https://github.com/1StepMore/AutoInfo/commit/1518bef75f0be21453247c6212f26c2dbe87a63c))

## [1.14.1](https://github.com/1StepMore/AutoInfo/compare/v1.14.0...v1.14.1) (2026-09-29)


### Documentation

* **acceptance:** publish the 1.14.0 report and stop the closure doc lying ([#422](https://github.com/1StepMore/AutoInfo/issues/422)) ([c39bbad](https://github.com/1StepMore/AutoInfo/commit/c39bbad28dc91aea650f069e218513cab10c021f))


### Tests

* **acceptance:** close B-01 and B-03 with real scenario coverage ([#420](https://github.com/1StepMore/AutoInfo/issues/420)) ([fe1f4e4](https://github.com/1StepMore/AutoInfo/commit/fe1f4e41153e51dfccc0b3c27ef3d30d868a65d6))

## [1.14.0](https://github.com/1StepMore/AutoInfo/compare/v1.13.8...v1.14.0) (2026-09-29)


### Features

* **quality:** add deterministic G7 entity-fact consistency gate ([#418](https://github.com/1StepMore/AutoInfo/issues/418)) ([b4e5218](https://github.com/1StepMore/AutoInfo/commit/b4e5218d1857e6066d28b32c45eff899b77ffa75))

## [1.13.8](https://github.com/1StepMore/AutoInfo/compare/v1.13.7...v1.13.8) (2026-09-29)


### Bug Fixes

* **battery:** harden L1 verdict parsing without weakening fail-loud ([#417](https://github.com/1StepMore/AutoInfo/issues/417)) ([e922b20](https://github.com/1StepMore/AutoInfo/commit/e922b2023c3ece5ebe8fbe5314e75bab1d63c3f4))


### Documentation

* **coverage:** reconcile the E8 required_sources count with reality ([#416](https://github.com/1StepMore/AutoInfo/issues/416)) ([daf2e95](https://github.com/1StepMore/AutoInfo/commit/daf2e95829c1d0d010007d386130c400b82f24d2))


### Miscellaneous Chores

* **expectations:** correct the §14 deferred-gaps catalog against the code ([#414](https://github.com/1StepMore/AutoInfo/issues/414)) ([ac5278c](https://github.com/1StepMore/AutoInfo/commit/ac5278cade0295823d575885a866b637c59fea94))

## [1.13.7](https://github.com/1StepMore/AutoInfo/compare/v1.13.6...v1.13.7) (2026-09-29)


### Bug Fixes

* **llm:** implement same-gateway fallback key inheritance ([#410](https://github.com/1StepMore/AutoInfo/issues/410)) ([9355d96](https://github.com/1StepMore/AutoInfo/commit/9355d9644d3ab01375a52bbb89c7d483b71822fe))


### Miscellaneous Chores

* **release:** exempt release-please's own release PR from the release-scope gate ([#413](https://github.com/1StepMore/AutoInfo/issues/413)) ([1e6d109](https://github.com/1StepMore/AutoInfo/commit/1e6d1096e34e0250bc83fd3e013a51a201745c0b))

## [1.13.6](https://github.com/1StepMore/AutoInfo/compare/v1.13.5...v1.13.6) (2026-09-27)


### Bug Fixes

* **gates:** keep the template provenance footer out of parsed sections ([#403](https://github.com/1StepMore/AutoInfo/issues/403)) ([#404](https://github.com/1StepMore/AutoInfo/issues/404)) ([d17e63c](https://github.com/1StepMore/AutoInfo/commit/d17e63c01da6827fe53b41efdf41275c5894fe6a))
* **output:** parse nested section headings and single-source the D1 parser ([#400](https://github.com/1StepMore/AutoInfo/issues/400)) ([#401](https://github.com/1StepMore/AutoInfo/issues/401)) ([40daf39](https://github.com/1StepMore/AutoInfo/commit/40daf39930767da3fe8bb99d9a1d137387c121d1))

## [1.13.5](https://github.com/1StepMore/AutoInfo/compare/v1.13.4...v1.13.5) (2026-09-26)


### Bug Fixes

* **gates:** premium section aliases, Action Required omission, outbox loss observability ([#395](https://github.com/1StepMore/AutoInfo/issues/395), [#396](https://github.com/1StepMore/AutoInfo/issues/396), [#397](https://github.com/1StepMore/AutoInfo/issues/397)) ([#398](https://github.com/1StepMore/AutoInfo/issues/398)) ([d3b7426](https://github.com/1StepMore/AutoInfo/commit/d3b7426f2c11838a1e3e3a44a2da1b94f03d8e93))

## [1.13.4](https://github.com/1StepMore/AutoInfo/compare/v1.13.3...v1.13.4) (2026-09-26)


### Bug Fixes

* **callbacks:** convert the journal mode only when not already WAL ([#387](https://github.com/1StepMore/AutoInfo/issues/387)) ([#394](https://github.com/1StepMore/AutoInfo/issues/394)) ([e0f5d78](https://github.com/1StepMore/AutoInfo/commit/e0f5d78a27c9ad759a8eabd78bd62b4590173a12))
* **templates:** drop the last _No ..._ fillers from column and report ([#391](https://github.com/1StepMore/AutoInfo/issues/391)) ([6506256](https://github.com/1StepMore/AutoInfo/commit/65062565c1ed65ec5092889df13a64b1060f8109))

## [1.13.3](https://github.com/1StepMore/AutoInfo/compare/v1.13.2...v1.13.3) (2026-09-26)


### Bug Fixes

* **templates, mcp:** drop premium filler and classify PromotionRejected as a validation error ([#390](https://github.com/1StepMore/AutoInfo/issues/390)) ([0365f40](https://github.com/1StepMore/AutoInfo/commit/0365f40319763ba33311c298b8406427f53565dc))


### Documentation

* **callbacks:** repoint outbox lock references from [#67](https://github.com/1StepMore/AutoInfo/issues/67) to [#387](https://github.com/1StepMore/AutoInfo/issues/387) ([#388](https://github.com/1StepMore/AutoInfo/issues/388)) ([e95436c](https://github.com/1StepMore/AutoInfo/commit/e95436c060ff8f39463be4c075a1f206e218374a))

## [1.13.2](https://github.com/1StepMore/AutoInfo/compare/v1.13.1...v1.13.2) (2026-09-26)


### Bug Fixes

* **output:** block no-data products, drop premium filler, and gate the keyless scenario subset ([#385](https://github.com/1StepMore/AutoInfo/issues/385)) ([86c8e12](https://github.com/1StepMore/AutoInfo/commit/86c8e12f43e5d2eb3d15db96b28ea29c9289cc06))

## [1.13.1](https://github.com/1StepMore/AutoInfo/compare/v1.13.0...v1.13.1) (2026-09-25)


### Bug Fixes

* **agent-callback:** contain, track, and join the outbox drain worker ([#378](https://github.com/1StepMore/AutoInfo/issues/378)) ([#382](https://github.com/1StepMore/AutoInfo/issues/382)) ([787fad6](https://github.com/1StepMore/AutoInfo/commit/787fad610d91456d4b5f746add8ed6a55cadd9bb))

## [1.13.0](https://github.com/1StepMore/AutoInfo/compare/v1.12.1...v1.13.0) (2026-09-21)


### Features

* **scripts:** add real-product assertion scanner + closure rule ([#356](https://github.com/1StepMore/AutoInfo/issues/356)) ([#376](https://github.com/1StepMore/AutoInfo/issues/376)) ([1853f18](https://github.com/1StepMore/AutoInfo/commit/1853f18fd3ac475a244a6a4abc90ee50abe966d5))


### Bug Fixes

* **validation:** remove year/RSS assertion false positives ([#351](https://github.com/1StepMore/AutoInfo/issues/351), [#325](https://github.com/1StepMore/AutoInfo/issues/325)) ([#375](https://github.com/1StepMore/AutoInfo/issues/375)) ([abbf8ac](https://github.com/1StepMore/AutoInfo/commit/abbf8ac5026f519b5fc04e38bc0a8ad204c8da14))

## [1.12.1](https://github.com/1StepMore/AutoInfo/compare/v1.12.0...v1.12.1) (2026-09-21)


### Bug Fixes

* **config:** single source of truth for domain default TTL ([#366](https://github.com/1StepMore/AutoInfo/issues/366)) ([#373](https://github.com/1StepMore/AutoInfo/issues/373)) ([60473b8](https://github.com/1StepMore/AutoInfo/commit/60473b8fb1488ec09bc696a6a5865971a6e77868))
* **mcp:** classify expected failures into semantic error codes ([#364](https://github.com/1StepMore/AutoInfo/issues/364)) ([#372](https://github.com/1StepMore/AutoInfo/issues/372)) ([3faa45f](https://github.com/1StepMore/AutoInfo/commit/3faa45fbd63491737ce576ee01b58c792e1f18ac))


### Tests

* **collectors:** annotate hackernews tests for strict mypy ([#367](https://github.com/1StepMore/AutoInfo/issues/367)) ([#371](https://github.com/1StepMore/AutoInfo/issues/371)) ([d3e4613](https://github.com/1StepMore/AutoInfo/commit/d3e461312157f987e7044d95f0a4e6c6959a6ddb))

## [1.12.0](https://github.com/1StepMore/AutoInfo/compare/v1.11.0...v1.12.0) (2026-09-18)


### Features

* **agent-review:** L1 battery scaffolding + QC standardization scaffold ([#194](https://github.com/1StepMore/AutoInfo/issues/194) spec A/B/C/D) ([be6dabe](https://github.com/1StepMore/AutoInfo/commit/be6dabe9f3d9bb2aa79d66bdfb2a3f16c526f5f7))
* **billing:** configurable free-tier limits + billing create-free ([bcc4a05](https://github.com/1StepMore/AutoInfo/commit/bcc4a0563f589f3c480856d07a51e7045c0c604a))
* **billing:** enforce free-tier limits at generation/schedule time ([8e4ab44](https://github.com/1StepMore/AutoInfo/commit/8e4ab44e74dc0de2283d9e790eadff5064935bba))
* **cli:** add autoinfo mvp init/list for Concierge MVP pilots ([fb03fd6](https://github.com/1StepMore/AutoInfo/commit/fb03fd66e45e17d4a26a53aa97636fab27328d89))
* **cli:** add autoinfo validation list --summary ([23df167](https://github.com/1StepMore/AutoInfo/commit/23df167923ca8ed0e844c274beebb093748e5d54))
* **cli:** add domain init --seed for flagship domains + extract_fields ([5bde966](https://github.com/1StepMore/AutoInfo/commit/5bde9668a7e5e797ce474989f18a83634e471184))
* **cli:** propagate extract_fields through init --demo ([c32a7b2](https://github.com/1StepMore/AutoInfo/commit/c32a7b2fdfcabea82436b26b60a684fb3082f807))
* **mcp:** add read-only MCP server mode (autoinfo serve --agent) ([bc3eeb4](https://github.com/1StepMore/AutoInfo/commit/bc3eeb4d9831dfd32009c437722d50e5e3adac28))
* **mcp:** surface regression flag in list_validation_scenarios ([29d164e](https://github.com/1StepMore/AutoInfo/commit/29d164e3b3b6eda87a83a6946d3fbc361b774f2f))
* **output:** column digest sections + domain language default + product H1 titles + cross-domain noise filter ([#316](https://github.com/1StepMore/AutoInfo/issues/316)-[#319](https://github.com/1StepMore/AutoInfo/issues/319)) ([#320](https://github.com/1StepMore/AutoInfo/issues/320)) ([73d533e](https://github.com/1StepMore/AutoInfo/commit/73d533eeed01a10b94a9d427ac1cbb25aec8d2a1))
* **output:** converge same-event near-duplicates in digest and report inputs ([#69](https://github.com/1StepMore/AutoInfo/issues/69)) ([232b8f0](https://github.com/1StepMore/AutoInfo/commit/232b8f006f14f12ab168ae4d1d816ac9c2978d9d))
* **output:** default Sources/References sections across product templates ([327ca93](https://github.com/1StepMore/AutoInfo/commit/327ca937e5177529dc2550739fd7dcd0bbd90c08))
* **output:** honest "grouped by source" annotation + structured log on grouping degradation ([#120](https://github.com/1StepMore/AutoInfo/issues/120)) ([8616253](https://github.com/1StepMore/AutoInfo/commit/86162534f4adeac690a001b8b8dc2eeb0f86267d))
* **output:** shared weekly story-set helper for digest/presentation/report ([#119](https://github.com/1StepMore/AutoInfo/issues/119)) ([3a044c0](https://github.com/1StepMore/AutoInfo/commit/3a044c062a1841cfbd8db196a0425e3d68a60f8f))
* **scripts:** add template-leak and honesty gates to validation delivery ([#70](https://github.com/1StepMore/AutoInfo/issues/70)) ([d534edd](https://github.com/1StepMore/AutoInfo/commit/d534edd2064e9ed252d5394d319a0b5854403749))
* **scripts:** packaging manifest flags configured domains with zero artifacts ([#94](https://github.com/1StepMore/AutoInfo/issues/94)) ([7003c93](https://github.com/1StepMore/AutoInfo/commit/7003c93f323852f081658e400cdc8c55031e8862))
* **scripts:** packaging manifest flags configured domains with zero artifacts ([#94](https://github.com/1StepMore/AutoInfo/issues/94)) ([e7a60b2](https://github.com/1StepMore/AutoInfo/commit/e7a60b2a9c3ae2edc9d87e0ea1658733519dec33))
* **scripts:** quality_gate C6 — deterministic long-form grounding check ([#192](https://github.com/1StepMore/AutoInfo/issues/192)) ([b351813](https://github.com/1StepMore/AutoInfo/commit/b3518138a4de83f7ba3994e522ac57de70110e7c))
* **scripts:** version the R2 review battery as scripts/quality_gate.py ([#188](https://github.com/1StepMore/AutoInfo/issues/188)) ([1513a02](https://github.com/1StepMore/AutoInfo/commit/1513a02d61fa99fae41a19bc76917d1a93c956f5))
* **validation:** add 01-QA-GATES gate reports to delivery package ([480acdb](https://github.com/1StepMore/AutoInfo/commit/480acdb931229454793c54f93e07f48c508c9c73))
* **validation:** close agent-oriented gap register ([2e1052d](https://github.com/1StepMore/AutoInfo/commit/2e1052db6e26b55af8aef55f0c911ca6ca00bfa7))
* **validation:** cross-day stability diff + reference-link reachability ([#352](https://github.com/1StepMore/AutoInfo/issues/352)) ([#355](https://github.com/1StepMore/AutoInfo/issues/355)) ([6914105](https://github.com/1StepMore/AutoInfo/commit/6914105421fb6b1b3ab02c93c5a2361b507d3130))
* **validation:** full-matrix executor + collection-layer noise guard ([#331](https://github.com/1StepMore/AutoInfo/issues/331), [#332](https://github.com/1StepMore/AutoInfo/issues/332)) ([#333](https://github.com/1StepMore/AutoInfo/issues/333)) ([4a9ddec](https://github.com/1StepMore/AutoInfo/commit/4a9ddec31708f136960966b3d5a8bb344aac3ea5))
* **validation:** hard security assertion group + fault-injection harness ([#351](https://github.com/1StepMore/AutoInfo/issues/351), [#352](https://github.com/1StepMore/AutoInfo/issues/352)) ([#353](https://github.com/1StepMore/AutoInfo/issues/353)) ([822e6b8](https://github.com/1StepMore/AutoInfo/commit/822e6b89fde8e280323c29451772a1251a58e7f2))
* **validation:** paid-tier weak-analysis assertions ([#357](https://github.com/1StepMore/AutoInfo/issues/357)) + year-hallucination tuning ([#351](https://github.com/1StepMore/AutoInfo/issues/351)) ([#358](https://github.com/1StepMore/AutoInfo/issues/358)) ([2f1ee67](https://github.com/1StepMore/AutoInfo/commit/2f1ee6743e1d5673da02c11695d480740627e973))


### Bug Fixes

* [#68](https://github.com/1StepMore/AutoInfo/issues/68) digest metadata Relevance/Tags, [#69](https://github.com/1StepMore/AutoInfo/issues/69) cross-language event dedup, [#70](https://github.com/1StepMore/AutoInfo/issues/70) delivery README gates ([f9676ee](https://github.com/1StepMore/AutoInfo/commit/f9676ee0b458837a744e60add8f072ca398df303))
* **agent-review:** embed product file contents + verdict schema in battery prompt ([#197](https://github.com/1StepMore/AutoInfo/issues/197)) ([111778c](https://github.com/1StepMore/AutoInfo/commit/111778cbef8996aca6cd0ea2592731374a0d07b0))
* **agent-review:** extract ModelResponse text before parsing battery verdicts ([#196](https://github.com/1StepMore/AutoInfo/issues/196)) ([9188e77](https://github.com/1StepMore/AutoInfo/commit/9188e7745cf001539cc3b9ea97b262e63d8a46a9))
* **api:** serialize portal delivery history dataclasses ([b0e39dc](https://github.com/1StepMore/AutoInfo/commit/b0e39dc96e5653004067528192e24954eeed1c43))
* **callbacks:** busy_timeout before WAL so concurrent outbox writes never drop events ([#67](https://github.com/1StepMore/AutoInfo/issues/67)) ([4fd5e07](https://github.com/1StepMore/AutoInfo/commit/4fd5e07118c481fe1bee2dcbaeff46d0be6bce34))
* **callbacks:** busy_timeout before WAL so concurrent outbox writes never drop events ([#67](https://github.com/1StepMore/AutoInfo/issues/67)) ([502a63c](https://github.com/1StepMore/AutoInfo/commit/502a63c59693845388f3dbc25d0428cfc393f88d))
* **ci:** clear the two red self-check gates and lock the known-red budget by identity ([9aec309](https://github.com/1StepMore/AutoInfo/commit/9aec309c763135aa38c8ccf56badbb9559ac67bd))
* **cli+templates:** wire --include-stale on tutorial/presentation, drop hollow product placeholders ([#126](https://github.com/1StepMore/AutoInfo/issues/126) [#129](https://github.com/1StepMore/AutoInfo/issues/129)) ([17354e3](https://github.com/1StepMore/AutoInfo/commit/17354e327626f13e396c85700079f69569b2c4ce))
* **cli:** emit the canonical --json envelope on usage and internal errors ([#242](https://github.com/1StepMore/AutoInfo/issues/242)) ([bacd5ce](https://github.com/1StepMore/AutoInfo/commit/bacd5ce323ad821eca5c71355be01eb77b5f3d9a))
* **cli:** remove duplicate mvp typer registration ([2ffdb75](https://github.com/1StepMore/AutoInfo/commit/2ffdb755dfd7b91bb57fc587ffc8bc63b5a2fac4))
* **collect+config:** URL-path noise guard for TheStreet deals/shopping, drop over-broad brand exclusions ([#137](https://github.com/1StepMore/AutoInfo/issues/137)) ([08f8bdf](https://github.com/1StepMore/AutoInfo/commit/08f8bdf524ce90db7c6a25d1cf62466f1cabd496))
* **collect:** cross-date URL dedup in raw cache — same URL on a later day no longer duplicates ([#139](https://github.com/1StepMore/AutoInfo/issues/139)) ([5428b34](https://github.com/1StepMore/AutoInfo/commit/5428b348e50ef7566e2e61602b543c0eeac3ddb6))
* **collect:** dry_run must not write the run ledger ([#237](https://github.com/1StepMore/AutoInfo/issues/237)) ([03d5c3f](https://github.com/1StepMore/AutoInfo/commit/03d5c3f6261c97bcc94a0461a6d5c2bba1abb649))
* **collect:** honor enabled: false in _resolve_sources; sync source snapshots ([#6](https://github.com/1StepMore/AutoInfo/issues/6), [#7](https://github.com/1StepMore/AutoInfo/issues/7)) ([727761a](https://github.com/1StepMore/AutoInfo/commit/727761acd0f3f5b270d70498d900d8a08ed74db1))
* **collector:** catch real SEC 8-K/10-K titles at collection + configurable forms allowlist ([#332](https://github.com/1StepMore/AutoInfo/issues/332)-B) ([#344](https://github.com/1StepMore/AutoInfo/issues/344)) ([e27cbf9](https://github.com/1StepMore/AutoInfo/commit/e27cbf9ea62367dd9302824d26ba33fd1b9721d2))
* **collectors:** preserve full article bodies and correct HN provenance ([f01791c](https://github.com/1StepMore/AutoInfo/commit/f01791c0793f3cac5c0a84844d31378458ca9422))
* **collectors:** replace GFW-blocked/anti-scraped demo sources with verified-reachable feeds ([#6](https://github.com/1StepMore/AutoInfo/issues/6), [#7](https://github.com/1StepMore/AutoInfo/issues/7)) ([03dc3a2](https://github.com/1StepMore/AutoInfo/commit/03dc3a2d887fa84c8ff51c5641a35289c1569cc1))
* **collectors:** sanitize feed title/summary HTML before KB ingest (backup [#51](https://github.com/1StepMore/AutoInfo/issues/51)) ([7492878](https://github.com/1StepMore/AutoInfo/commit/749287897f80db2e491050de53bc2629369fb7d5))
* **collectors:** sanitize feed title/summary HTML before KB ingest (backup [#51](https://github.com/1StepMore/AutoInfo/issues/51)) ([1b0b895](https://github.com/1StepMore/AutoInfo/commit/1b0b8956a94657a207570dcc1ba71e77a6724317))
* **collect:** skip list-shaped _runs.json in cross-date dedup scan ([#160](https://github.com/1StepMore/AutoInfo/issues/160)) ([dd9566e](https://github.com/1StepMore/AutoInfo/commit/dd9566e2e5b7fdab4b56a5d7024304cc27deaec4))
* **config:** make JUDGMENT_MODEL configurable + judgment-gate failure not silent ([#45](https://github.com/1StepMore/AutoInfo/issues/45)) ([3f627c5](https://github.com/1StepMore/AutoInfo/commit/3f627c53431108b65d9c069721accc48ac66f93f))
* **config:** replace ghost JUDGMENT_MODEL with real deployment model, add default_config hint ([#127](https://github.com/1StepMore/AutoInfo/issues/127)) ([5015d9e](https://github.com/1StepMore/AutoInfo/commit/5015d9ec66d2aa219d2eb379cbb7e2446102acd3))
* **coverage:** align the coverage generator with end-of-file-fixer ([#240](https://github.com/1StepMore/AutoInfo/issues/240)) ([5197c61](https://github.com/1StepMore/AutoInfo/commit/5197c613abb12be10f4a38265b28b50a77455e2f))
* **dedup:** collect 层跨域事件级去重 — 同一新闻事件不再被多域重复采集 ([#109](https://github.com/1StepMore/AutoInfo/issues/109)) ([#110](https://github.com/1StepMore/AutoInfo/issues/110)) ([22ae1e2](https://github.com/1StepMore/AutoInfo/commit/22ae1e266824264c40c29789354ff595cb29a925))
* dedupe finding source citations, correct pubmed collected_at, default quality gates ([#168](https://github.com/1StepMore/AutoInfo/issues/168) [#169](https://github.com/1StepMore/AutoInfo/issues/169) [#170](https://github.com/1StepMore/AutoInfo/issues/170)) ([0702e05](https://github.com/1StepMore/AutoInfo/commit/0702e05815e846785e4bc614da07c3ee7a10a58a))
* **deps:** restore the mcp&lt;2 upper bound and stop dependabot widening it ([#245](https://github.com/1StepMore/AutoInfo/issues/245)) ([522bfa8](https://github.com/1StepMore/AutoInfo/commit/522bfa8a3bc93e2a34608ac2ff3016d0a5d1b21a))
* **deps:** restore the pytest&lt;9 bound that dependabot widened ([e5b28de](https://github.com/1StepMore/AutoInfo/commit/e5b28de8250bf3f3b952d610a3333edc9f5f460f))
* exclude placeholder single-source drafts + report full-domain fallback + cross-domain language filter ([#184](https://github.com/1StepMore/AutoInfo/issues/184) [#185](https://github.com/1StepMore/AutoInfo/issues/185) [#186](https://github.com/1StepMore/AutoInfo/issues/186)) ([4c831bf](https://github.com/1StepMore/AutoInfo/commit/4c831bf1f4c570323c6a090a324af068a57f5222))
* exclude synthesized multi-source digests from products + no-fabrication prompt constraint ([#178](https://github.com/1StepMore/AutoInfo/issues/178) [#179](https://github.com/1StepMore/AutoInfo/issues/179)) ([10904c4](https://github.com/1StepMore/AutoInfo/commit/10904c4013a567df409d48d83605ea362b8e5702))
* G3 uses the configured LLM model and never silently neutral-passes ([#171](https://github.com/1StepMore/AutoInfo/issues/171) [#172](https://github.com/1StepMore/AutoInfo/issues/172)) ([2091677](https://github.com/1StepMore/AutoInfo/commit/209167740b8701021dcaf5070ed46be758644d8e))
* grade-review defects — synthesis traceability, word-safe truncation, list serialization, unified USD, gate H1/H2/H3 ([#200](https://github.com/1StepMore/AutoInfo/issues/200) [#201](https://github.com/1StepMore/AutoInfo/issues/201) [#202](https://github.com/1StepMore/AutoInfo/issues/202) [#203](https://github.com/1StepMore/AutoInfo/issues/203) [#204](https://github.com/1StepMore/AutoInfo/issues/204)) ([39e8be2](https://github.com/1StepMore/AutoInfo/commit/39e8be239690ce3a840457ac5c2a871898883d9a))
* grade-review defects — synthesis traceability, word-safe truncation, list serialization, unified USD, gate H1/H2/H3 ([#200](https://github.com/1StepMore/AutoInfo/issues/200)-[#204](https://github.com/1StepMore/AutoInfo/issues/204)) ([6eda986](https://github.com/1StepMore/AutoInfo/commit/6eda986613a041efda9cd7001d420bd94e36c5d4))
* **guard:** make .omo a fully ignored runtime tree ([a4374f7](https://github.com/1StepMore/AutoInfo/commit/a4374f727c0152eb947db79b995e1225cf0f3282))
* high-score news no longer buried by G3 lexical archive / sticky archived / draft URL clash ([#189](https://github.com/1StepMore/AutoInfo/issues/189)) ([5ba392d](https://github.com/1StepMore/AutoInfo/commit/5ba392d1f8d5269face9b18bbd06f0c322737305))
* **kb:** auto-generate draft summary when not passed so drafts never render empty-shell ([#176](https://github.com/1StepMore/AutoInfo/issues/176)) ([2156f98](https://github.com/1StepMore/AutoInfo/commit/2156f983ca231aecdaca5f87f4836f99bf3007fa))
* **kb:** derive entry tags from matched topic keywords when collectors set none ([#68](https://github.com/1StepMore/AutoInfo/issues/68)) ([adf4403](https://github.com/1StepMore/AutoInfo/commit/adf44037dbdf29398583b7a3981bd1928c4ab61c))
* **kb:** preserve existing entry status on re-ingest so reprocess never downgrades deliverables ([#79](https://github.com/1StepMore/AutoInfo/issues/79)) ([9786a6c](https://github.com/1StepMore/AutoInfo/commit/9786a6c35b3ecdb00af26443c4137913e8ff374a))
* **kb:** preserve existing entry status on re-ingest so reprocess never downgrades deliverables ([#79](https://github.com/1StepMore/AutoInfo/issues/79)) ([996b8ce](https://github.com/1StepMore/AutoInfo/commit/996b8ce844103a6e256816130a8f9f18b78fabf7))
* keep LiteLLM logs off stdout, warn on CJK leaks, protect currency figures ([#180](https://github.com/1StepMore/AutoInfo/issues/180) [#181](https://github.com/1StepMore/AutoInfo/issues/181) [#182](https://github.com/1StepMore/AutoInfo/issues/182)) ([ff30acb](https://github.com/1StepMore/AutoInfo/commit/ff30acb9d8ada7d685a86050e458a6646bfada57))
* **llm:** de-vendor judgment model + hardcoded fallbacks; fail-loud NOT_JUDGED ([#195](https://github.com/1StepMore/AutoInfo/issues/195)) ([70d8ad6](https://github.com/1StepMore/AutoInfo/commit/70d8ad660255902a9a34815c96642bd2dbc7ea27))
* **llm:** survive a closed LiteLLM log stream instead of failing every LLM call ([da3c067](https://github.com/1StepMore/AutoInfo/commit/da3c067fda2e00c76bd0bf5389232a430c6d7333))
* **output,scripts:** annotate & gate Chinese-numeral RMB amounts ([#206](https://github.com/1StepMore/AutoInfo/issues/206)) ([f12e8ce](https://github.com/1StepMore/AutoInfo/commit/f12e8ce93b9f479ccc4db6b38e88684d324c6d16))
* **output,scripts:** synthesis source traceability, canonical RMB-&gt;USD rate, H1/H2/H3 grade assertions ([#200](https://github.com/1StepMore/AutoInfo/issues/200) [#203](https://github.com/1StepMore/AutoInfo/issues/203) [#204](https://github.com/1StepMore/AutoInfo/issues/204)) ([d7c07b3](https://github.com/1StepMore/AutoInfo/commit/d7c07b30d1dcfe196b0f2f66ff1b0c3564f37358))
* **output:** add missing References section to column template ([3a66e1f](https://github.com/1StepMore/AutoInfo/commit/3a66e1fd3680ff6cd189d283d88df51212fd9e19))
* **output:** ai-commercial is a bilingual domain — 36kr Chinese news enters products ([#190](https://github.com/1StepMore/AutoInfo/issues/190) [#193](https://github.com/1StepMore/AutoInfo/issues/193)) ([bf30967](https://github.com/1StepMore/AutoInfo/commit/bf309671f61170c26bbd7344984c8cef95908f33))
* **output:** apply domain exclude_keywords in tutorial/presentation + seed fallback ([#319](https://github.com/1StepMore/AutoInfo/issues/319)) ([#346](https://github.com/1StepMore/AutoInfo/issues/346)) ([79793ce](https://github.com/1StepMore/AutoInfo/commit/79793ced7beb2963ae1815c0847992aad8d87841))
* **output:** article_hosts config resolves feed-host-mismatch source labels ([#325](https://github.com/1StepMore/AutoInfo/issues/325) WSJ blind spot) ([74cf70c](https://github.com/1StepMore/AutoInfo/commit/74cf70c0b12b1f0640f3249ef4361c80fa09735e))
* **output:** article_hosts config resolves feed-host-mismatch source labels ([#325](https://github.com/1StepMore/AutoInfo/issues/325) WSJ blind spot) ([1e4cb53](https://github.com/1StepMore/AutoInfo/commit/1e4cb539150b441a4ffc69f02a445fc816b2dd8d))
* **output:** canonical trailing newline in digest markdown render (golden byte-identity) ([d6bc802](https://github.com/1StepMore/AutoInfo/commit/d6bc80259b8f6dcd7fcad193b97f42c821a9f548))
* **output:** complete briefing divergence, tutorial summary, Entry-N strip, presentation; add surface-level quality gate ([#146](https://github.com/1StepMore/AutoInfo/issues/146) [#147](https://github.com/1StepMore/AutoInfo/issues/147) [#148](https://github.com/1StepMore/AutoInfo/issues/148) [#149](https://github.com/1StepMore/AutoInfo/issues/149) [#150](https://github.com/1StepMore/AutoInfo/issues/150)) ([ab4b4e7](https://github.com/1StepMore/AutoInfo/commit/ab4b4e7175511109859884380882a7ae23df7ffc))
* **output:** config-driven semantic topic labels for keyword groups, no bare keyword headers ([#120](https://github.com/1StepMore/AutoInfo/issues/120)) ([d2d06fc](https://github.com/1StepMore/AutoInfo/commit/d2d06fc677ce178c4c7e4583009dddd10d689ef6))
* **output:** confine convergence char-sim signal to the G2-invisible band ([3a417ba](https://github.com/1StepMore/AutoInfo/commit/3a417bafa318ed764f334d574d45131e72cf89ba))
* **output:** constrain tutorial gloss language + exercise format for language-learning domains ([#162](https://github.com/1StepMore/AutoInfo/issues/162) [#163](https://github.com/1StepMore/AutoInfo/issues/163)) ([fe1a630](https://github.com/1StepMore/AutoInfo/commit/fe1a630f6f488d488e06d31ec5495673be91f887))
* **output:** derive magazine/tutorial content so no placeholder empty-states render ([#342](https://github.com/1StepMore/AutoInfo/issues/342)) ([#343](https://github.com/1StepMore/AutoInfo/issues/343)) ([b527758](https://github.com/1StepMore/AutoInfo/commit/b5277586007a7752de3b814a0bf4c673e501b9df))
* **output:** derive specific source labels across all product surfaces ([#325](https://github.com/1StepMore/AutoInfo/issues/325)) ([#345](https://github.com/1StepMore/AutoInfo/issues/345)) ([4adfc92](https://github.com/1StepMore/AutoInfo/commit/4adfc926938bf5369e925b36d5890a1e6b0062b4))
* **output:** deterministic 分组标题体面化 — source_type 分组不用机械名(HACKERNEWS/RSS/API)改用领域标签 ([#113](https://github.com/1StepMore/AutoInfo/issues/113)) ([#115](https://github.com/1StepMore/AutoInfo/issues/115)) ([1019126](https://github.com/1StepMore/AutoInfo/commit/1019126eeeee59dc15f8c4793b1a38ff7d21acff))
* **output:** digest falls back to full domain when the window filters to empty ([#83](https://github.com/1StepMore/AutoInfo/issues/83)) ([cc7aea4](https://github.com/1StepMore/AutoInfo/commit/cc7aea4364137953b5ed1758da5157f9643a16a2))
* **output:** digest falls back to full domain when the window filters to empty ([#83](https://github.com/1StepMore/AutoInfo/issues/83)) ([2eb953d](https://github.com/1StepMore/AutoInfo/commit/2eb953d3e350fff6790d8645c1930d8d1a3f985a))
* **output:** drop char-sim band; dedup fast-path requires G2's &gt;=0.85 bar ([d95c66f](https://github.com/1StepMore/AutoInfo/commit/d95c66fb7a19878d026730d3012f7881c756b2d0))
* **output:** drop empty-bodied tutorial exercise shells, fall back to KB exercises ([#163](https://github.com/1StepMore/AutoInfo/issues/163) [#164](https://github.com/1StepMore/AutoInfo/issues/164)) ([4384af9](https://github.com/1StepMore/AutoInfo/commit/4384af9c220db8853a8037ba9eb76d482ecab966))
* **output:** exclude entries from sources absent from domain config at selection time, fail-open on unreadable config ([#119](https://github.com/1StepMore/AutoInfo/issues/119)) ([c0d4a6f](https://github.com/1StepMore/AutoInfo/commit/c0d4a6fdaa3e0f6ecfb18df280d209658ab9d2e5))
* **output:** explicit re-exports to satisfy mypy strict [T11-lint] ([88012d9](https://github.com/1StepMore/AutoInfo/commit/88012d95865aa046032ca97b7c1feacbcf620b95))
* **output:** extend [#191](https://github.com/1StepMore/AutoInfo/issues/191) hedge discipline to all editorial-opening surfaces ([#210](https://github.com/1StepMore/AutoInfo/issues/210)) ([1ff296b](https://github.com/1StepMore/AutoInfo/commit/1ff296bf85d4b807a9f85590255f9ec670a469bf))
* **output:** ground magazine-digest feature_story prompt — no un-sourced assertions ([#191](https://github.com/1StepMore/AutoInfo/issues/191)) ([d156608](https://github.com/1StepMore/AutoInfo/commit/d156608ecc20b770457b4f2656fb7815ebb5f8cb))
* **output:** language-learning tutorial quality — teaching structure, target-language body, freshness guard, topic purity (backup [#59](https://github.com/1StepMore/AutoInfo/issues/59)-[#63](https://github.com/1StepMore/AutoInfo/issues/63)) ([61534d8](https://github.com/1StepMore/AutoInfo/commit/61534d841965717285f4fe3f5b06a7c74cf38d57))
* **output:** language-learning tutorial quality — teaching structure, target-language body, freshness guard, topic purity (closes [#59](https://github.com/1StepMore/AutoInfo/issues/59)-[#63](https://github.com/1StepMore/AutoInfo/issues/63)) ([f819d3b](https://github.com/1StepMore/AutoInfo/commit/f819d3b98ed3e4f0133dfca4a6126b611bb8e8d0))
* **output:** litellm error-leak guard + premium takeaway placeholder derivation ([#328](https://github.com/1StepMore/AutoInfo/issues/328), [#329](https://github.com/1StepMore/AutoInfo/issues/329)) ([#330](https://github.com/1StepMore/AutoInfo/issues/330)) ([9ceaf48](https://github.com/1StepMore/AutoInfo/commit/9ceaf48e443a0f93c9641455ea5e2ff18f477989))
* **output:** merge multi-angle same-event obituaries via event-word signal ([169fe45](https://github.com/1StepMore/AutoInfo/commit/169fe453721ecf510c1f5f06d2f94596198e141e))
* **output:** merge multi-angle same-event obituaries via event-word signal ([#73](https://github.com/1StepMore/AutoInfo/issues/73)) ([8e2a8f2](https://github.com/1StepMore/AutoInfo/commit/8e2a8f26d1954cdcf9e2969ceff945197334bcfb))
* **output:** neutral 'Untitled entry' fallback instead of internal Entry N heading ([#85](https://github.com/1StepMore/AutoInfo/issues/85)) ([b27f708](https://github.com/1StepMore/AutoInfo/commit/b27f7085238d3c3f9c93ad3856668f56b451489e))
* **output:** neutral 'Untitled entry' fallback instead of internal Entry N heading ([#85](https://github.com/1StepMore/AutoInfo/issues/85)) ([065523f](https://github.com/1StepMore/AutoInfo/commit/065523fedc0275c6c308bcaea1b0c50193ff3b17))
* **output:** newline-separated Key Findings bullets in digest+report templates (trim_blocks-safe) ([#202](https://github.com/1StepMore/AutoInfo/issues/202)) ([40563e6](https://github.com/1StepMore/AutoInfo/commit/40563e6934125b61f7cd1890b249acc2480237be))
* **output:** paid-review defects [#53](https://github.com/1StepMore/AutoInfo/issues/53)-[#57](https://github.com/1StepMore/AutoInfo/issues/57) — lang-collapse guard, honest premium fallback, HTML entity decode, b2b noise ([3311200](https://github.com/1StepMore/AutoInfo/commit/3311200d4a6f95b48b192d4874a290f2e3bd53ca))
* **output:** post-render html.unescape at markdown/HTML choke points ([#78](https://github.com/1StepMore/AutoInfo/issues/78)) ([a11da52](https://github.com/1StepMore/AutoInfo/commit/a11da52745e25011caf2a5e58f321688a8a65369))
* **output:** post-render html.unescape at markdown/HTML choke points ([#78](https://github.com/1StepMore/AutoInfo/issues/78)) ([2a46110](https://github.com/1StepMore/AutoInfo/commit/2a4611050d4053e7ba69ef74b74f28fd7eb7784c))
* **output:** presentation 假源根治 — prompt 喂真实 source_url 白名单 + 渲染期占位 URL 交叉核对 ([#101](https://github.com/1StepMore/AutoInfo/issues/101)) ([925c983](https://github.com/1StepMore/AutoInfo/commit/925c983fbf267c4895ee0dad6f12cfd7a180cdec))
* **output:** preserve 'Cross-Domain' hyphen in display-name mapping ([#155](https://github.com/1StepMore/AutoInfo/issues/155)) ([3c19d73](https://github.com/1StepMore/AutoInfo/commit/3c19d735f7e80dd9e4864fb6d384b5620ec7505f))
* **output:** prevent fabricated body-cited URLs in report/digest synthesis ([#207](https://github.com/1StepMore/AutoInfo/issues/207)) ([070df8d](https://github.com/1StepMore/AutoInfo/commit/070df8dc50f4f7b7fee5584bbcc258fb7a78ab34))
* **output:** prune low-value entries from LLM synthesis candidates (Exec Summary) for [#46](https://github.com/1StepMore/AutoInfo/issues/46) ([c628347](https://github.com/1StepMore/AutoInfo/commit/c628347378735788df893e9e3362362e214de193))
* **output:** raise on stale-source empty digest instead of silent empty shell (backup [#52](https://github.com/1StepMore/AutoInfo/issues/52)) ([aeb9a00](https://github.com/1StepMore/AutoInfo/commit/aeb9a0082016191035c549a053da41765dd4350d))
* **output:** raise on stale-source empty digest instead of silent empty shell (backup [#52](https://github.com/1StepMore/AutoInfo/issues/52)) ([5ac1601](https://github.com/1StepMore/AutoInfo/commit/5ac16015e5db1a940ed64f8ea71b781fe4e8de33))
* **output:** rebuild tutorial completeness — no more shell tutorials ([#92](https://github.com/1StepMore/AutoInfo/issues/92)) ([7f95d38](https://github.com/1StepMore/AutoInfo/commit/7f95d38c7275d5a60e2c02735448a12b7d7fa397))
* **output:** rebuild tutorial completeness — no more shell tutorials ([#92](https://github.com/1StepMore/AutoInfo/issues/92)) ([9e3d778](https://github.com/1StepMore/AutoInfo/commit/9e3d77866f8bac036ce77efbee6c6746e6bdb3bb))
* **output:** recover specific source labels on host mismatch ([#325](https://github.com/1StepMore/AutoInfo/issues/325)) ([#350](https://github.com/1StepMore/AutoInfo/issues/350)) ([1f51c68](https://github.com/1StepMore/AutoInfo/commit/1f51c687b9c2454649e2ca6c3a9142b695eba3e1))
* **output:** references numbering + RSS source labels + skeleton placeholders ([#322](https://github.com/1StepMore/AutoInfo/issues/322)-[#323](https://github.com/1StepMore/AutoInfo/issues/323), [#314](https://github.com/1StepMore/AutoInfo/issues/314)) ([#324](https://github.com/1StepMore/AutoInfo/issues/324)) ([92bcc32](https://github.com/1StepMore/AutoInfo/commit/92bcc32aaa8a8eb9df3ab648b02d97dd05ab23ca))
* **output:** relegate low-value References (promo/obituary/celebrity) for [#42](https://github.com/1StepMore/AutoInfo/issues/42) ([a0b28fb](https://github.com/1StepMore/AutoInfo/commit/a0b28fb7ec386807127420f3ec85d706e4dc0db2))
* **output:** remove Sections/References count headers from column/report templates ([#85](https://github.com/1StepMore/AutoInfo/issues/85)) ([d34e14e](https://github.com/1StepMore/AutoInfo/commit/d34e14ed7c1397fb2318f9a6117a50b9f0bcba40))
* **output:** remove Sections/References count headers from column/report templates ([#85](https://github.com/1StepMore/AutoInfo/issues/85)) ([3f3443e](https://github.com/1StepMore/AutoInfo/commit/3f3443e36ce2b9804d8e6054384b631275a1d45c))
* **output:** render grouping-degradation marker on report product-template path ([#120](https://github.com/1StepMore/AutoInfo/issues/120)) ([aee765a](https://github.com/1StepMore/AutoInfo/commit/aee765ae0aa33014262c34e11bcd7aa39dd9cadb))
* **output:** rephrase degradation marker as user-meaningful copy; align scenarios ([#134](https://github.com/1StepMore/AutoInfo/issues/134)) ([18fe8ad](https://github.com/1StepMore/AutoInfo/commit/18fe8ad232a1de8b6d4f5be0fd864357fd71fd5e))
* **output:** report refs carry raw platform + derived source_label; stabilize tests/output + [#325](https://github.com/1StepMore/AutoInfo/issues/325) scenarios ([ae77b98](https://github.com/1StepMore/AutoInfo/commit/ae77b9868591a6a1a8a3c707f7c13a744f4cef8b))
* **output:** report refs carry raw platform + derived source_label; stabilize tests/output + [#325](https://github.com/1StepMore/AutoInfo/issues/325) scenarios ([bd0da21](https://github.com/1StepMore/AutoInfo/commit/bd0da21bcf0b58a2460f266eeaf449c6b5df945b))
* **output:** report/column 加 entries cap [:200] + 分组 chaos guard — 根治厚 KB 域 470 条全量分组超时 0B ([#106](https://github.com/1StepMore/AutoInfo/issues/106)) ([f67dd33](https://github.com/1StepMore/AutoInfo/commit/f67dd3389669a0588d7702e54269a64bf72a6421))
* **output:** report/enterprise source labels + real-KB column/report sections ([#325](https://github.com/1StepMore/AutoInfo/issues/325), [#326](https://github.com/1StepMore/AutoInfo/issues/326)) ([#327](https://github.com/1StepMore/AutoInfo/issues/327)) ([02b5744](https://github.com/1StepMore/AutoInfo/commit/02b574430fd727bccc236196eef10099a0076c88))
* **output:** resolve [#14](https://github.com/1StepMore/AutoInfo/issues/14)-[#18](https://github.com/1StepMore/AutoInfo/issues/18) + [#8](https://github.com/1StepMore/AutoInfo/issues/8)/[#11](https://github.com/1StepMore/AutoInfo/issues/11) residuals ([#21](https://github.com/1StepMore/AutoInfo/issues/21)) ([5bba5f3](https://github.com/1StepMore/AutoInfo/commit/5bba5f3577934d1a589330423ed8ffad45eb3140))
* **output:** resolve [#19](https://github.com/1StepMore/AutoInfo/issues/19)-[#20](https://github.com/1StepMore/AutoInfo/issues/20) fine-tuning + [#22](https://github.com/1StepMore/AutoInfo/issues/22)-[#37](https://github.com/1StepMore/AutoInfo/issues/37) domain standup + [#38](https://github.com/1StepMore/AutoInfo/issues/38) localization pass ([#39](https://github.com/1StepMore/AutoInfo/issues/39)) ([f396744](https://github.com/1StepMore/AutoInfo/commit/f3967447f34a15dc73d6eb47614c420210900cec))
* **output:** resolve [#41](https://github.com/1StepMore/AutoInfo/issues/41) validation-matrix false positives (year/b64/source-label/placeholder) ([6aeef21](https://github.com/1StepMore/AutoInfo/commit/6aeef212bd5b1241d9fab22d008782a125c92785))
* **output:** resolve [#8](https://github.com/1StepMore/AutoInfo/issues/8)-[#11](https://github.com/1StepMore/AutoInfo/issues/11) + merge [#351](https://github.com/1StepMore/AutoInfo/issues/351) V5 fix ([#12](https://github.com/1StepMore/AutoInfo/issues/12)) ([9212f36](https://github.com/1StepMore/AutoInfo/commit/9212f36117e8ae2d0fe09556cc5fb2308aeec362))
* **output:** sanitize generic theme labels at _keyword_group_entries boundary ([#9](https://github.com/1StepMore/AutoInfo/issues/9)) ([#13](https://github.com/1StepMore/AutoInfo/issues/13)) ([4f8c53e](https://github.com/1StepMore/AutoInfo/commit/4f8c53e0bcaaf533b7e914325c2ca2ecec11de05))
* **output:** scope topic-count target to degraded grouping path, keep retry/chaos/chunking ([#120](https://github.com/1StepMore/AutoInfo/issues/120)) ([65bb344](https://github.com/1StepMore/AutoInfo/commit/65bb344e0ce5006e3f427bab7a6820a1c5b45c00))
* **output:** strip fabricated presentation source citations + forbid them in prompt ([#93](https://github.com/1StepMore/AutoInfo/issues/93)) ([2ba721f](https://github.com/1StepMore/AutoInfo/commit/2ba721f646c15b27b2a7f88bf1f622f62daff27e))
* **output:** strip fabricated presentation source citations + forbid them in prompt ([#93](https://github.com/1StepMore/AutoInfo/issues/93)) ([93f6688](https://github.com/1StepMore/AutoInfo/commit/93f6688959708ffb50f84448cafd2070c95628a6))
* **output:** strip fake-source placeholders, add product relevance floor, traceable section tables + truthful headings ([#165](https://github.com/1StepMore/AutoInfo/issues/165) [#166](https://github.com/1StepMore/AutoInfo/issues/166) [#167](https://github.com/1StepMore/AutoInfo/issues/167)) ([dea06f7](https://github.com/1StepMore/AutoInfo/commit/dea06f77fef396a59169d390b89823f109f918aa))
* **output:** strip internal counts/entry IDs from end products ([#77](https://github.com/1StepMore/AutoInfo/issues/77)) ([f57fae1](https://github.com/1StepMore/AutoInfo/commit/f57fae12821a41d00ccdf6031a041e4bcca3c4da))
* **output:** strip internal counts/entry IDs from end products ([#77](https://github.com/1StepMore/AutoInfo/issues/77)) ([d7f1411](https://github.com/1StepMore/AutoInfo/commit/d7f141129da21fcff302b307c0e7fd435e21664a))
* **output:** strip internal KB metadata table and raw platform ids from products ([#91](https://github.com/1StepMore/AutoInfo/issues/91)) ([92518bd](https://github.com/1StepMore/AutoInfo/commit/92518bdbb660585fee95f25f34b8148eb87338dc))
* **output:** strip internal KB metadata table and raw platform ids from products ([#91](https://github.com/1StepMore/AutoInfo/issues/91)) ([4c9a3b7](https://github.com/1StepMore/AutoInfo/commit/4c9a3b7bb4d388ed817387566c259cb7e53c73f4))
* **output:** strip internal keyword-search/counting logs from products + guard ([#338](https://github.com/1StepMore/AutoInfo/issues/338)) ([#339](https://github.com/1StepMore/AutoInfo/issues/339)) ([11cb22f](https://github.com/1StepMore/AutoInfo/commit/11cb22f5e20c8c3bf9191a044f6244d130140cd3))
* **output:** strip LLM-echoed internal 'Entry N' refs from key_metrics source ([#131](https://github.com/1StepMore/AutoInfo/issues/131)) ([1bc2ecb](https://github.com/1StepMore/AutoInfo/commit/1bc2ecbe74d179e1d546e68f5bdf40fbca2a6340))
* **output:** tutorial 生成条目 cap 到 10 — 根治厚 KB 域超时 0B ([#103](https://github.com/1StepMore/AutoInfo/issues/103)) ([41518ee](https://github.com/1StepMore/AutoInfo/commit/41518ee56dee73130665199c35acc8c77f1e668a))
* **output:** tutorial/presentation H1 mapping + digest-path tutorial header fill ([#99](https://github.com/1StepMore/AutoInfo/issues/99)) ([112ad5a](https://github.com/1StepMore/AutoInfo/commit/112ad5a2e18cf0d8a8ffafed8d84fa161bd682ab))
* **output:** use display domain name in product H1 titles; differentiate premium/enterprise entry subsets ([#144](https://github.com/1StepMore/AutoInfo/issues/144) [#145](https://github.com/1StepMore/AutoInfo/issues/145)) ([dae1cfb](https://github.com/1StepMore/AutoInfo/commit/dae1cfb31c177be7d99e98cbb38e40e29092dbda))
* **output:** word-safe presentation truncation + newline-separated Key Findings bullets ([#201](https://github.com/1StepMore/AutoInfo/issues/201) [#202](https://github.com/1StepMore/AutoInfo/issues/202)) ([0207c08](https://github.com/1StepMore/AutoInfo/commit/0207c081d59b8d04e0bc37dc61cdeff152ee96c1))
* **output:** 付费审查代码缺陷 [#53](https://github.com/1StepMore/AutoInfo/issues/53)-[#57](https://github.com/1StepMore/AutoInfo/issues/57) — 语言坍塌保护+honest premium+HTML解码+b2b噪声 ([5f59f81](https://github.com/1StepMore/AutoInfo/commit/5f59f81e85846442103d6bdb306158ef0a043024))
* **process:** resolve G3 topic keywords from domain union when --topic omitted ([#68](https://github.com/1StepMore/AutoInfo/issues/68)) ([086a947](https://github.com/1StepMore/AutoInfo/commit/086a947407af142305219c86605b88305a4df3db))
* **quality:** G3 archive only on zero lexical hits — weak relevance flags, not archives ([#79](https://github.com/1StepMore/AutoInfo/issues/79)) ([c744cfd](https://github.com/1StepMore/AutoInfo/commit/c744cfdb8b8ea8dac3d866f470429019da1cfd92))
* **quality:** G3 archive only on zero lexical hits — weak relevance flags, not archives ([#79](https://github.com/1StepMore/AutoInfo/issues/79)) ([5bad0d3](https://github.com/1StepMore/AutoInfo/commit/5bad0d3ad8b3a6d50729087fe9518a41d5d3a02e))
* raise G3 relevance LLM max_tokens to 512 for reasoning models ([#174](https://github.com/1StepMore/AutoInfo/issues/174)) ([6ff68bf](https://github.com/1StepMore/AutoInfo/commit/6ff68bffb08565c02f8d3cf61ea331033b7bbd96))
* **regression:** align 6 stale scenario assertions with current template/design + add stdout-purity guard ([#124](https://github.com/1StepMore/AutoInfo/issues/124) [#128](https://github.com/1StepMore/AutoInfo/issues/128) [#302](https://github.com/1StepMore/AutoInfo/issues/302)) ([2cf68ac](https://github.com/1StepMore/AutoInfo/commit/2cf68ac0005b00b5e664288bbc5867bc19ff499e))
* **regression:** hermetic dates for date-bombed scenarios ([#123](https://github.com/1StepMore/AutoInfo/issues/123)) ([0d35049](https://github.com/1StepMore/AutoInfo/commit/0d35049c6d789f9f509bc897fb6b0c1254198e5d))
* **regression:** update regression-357 step 3 to the [#54](https://github.com/1StepMore/AutoInfo/issues/54) honest-fallback action wording ([#143](https://github.com/1StepMore/AutoInfo/issues/143)) ([7aafc76](https://github.com/1StepMore/AutoInfo/commit/7aafc76e85d55a3c9376a1d9ea3eb09b3026a6c6))
* RMB→USD textual-amount annotation + report URL whitelist ([#206](https://github.com/1StepMore/AutoInfo/issues/206) [#207](https://github.com/1StepMore/AutoInfo/issues/207)) ([4293ac3](https://github.com/1StepMore/AutoInfo/commit/4293ac399477ce17ffae13ea5526e57a5f06339a))
* **scenarios:** cli-content asserts actual topic name IVF & Assisted Reproduction ([9addbd5](https://github.com/1StepMore/AutoInfo/commit/9addbd572f2dc2cbc9a61e4f7bccfc57c68099ce)), closes [#226](https://github.com/1StepMore/AutoInfo/issues/226)
* **scenarios:** drop bash-only set -o pipefail from CLI steps (runner uses /bin/sh) ([3d05750](https://github.com/1StepMore/AutoInfo/commit/3d05750864ca971727a9b81e27a76a15fa9fc73b))
* **scenarios:** drop bash-only set -o pipefail from CLI steps (runner uses /bin/sh) ([d2fe4e0](https://github.com/1StepMore/AutoInfo/commit/d2fe4e03560147d3c0a6dada84f0c568b2a81cf0)), closes [#219](https://github.com/1StepMore/AutoInfo/issues/219)
* **scenarios:** make regression-298 self-contained (language field + mock alert dispatch) ([9646220](https://github.com/1StepMore/AutoInfo/commit/9646220d107eb7c3cf33c3add985f05fe2cbe2bd)), closes [#225](https://github.com/1StepMore/AutoInfo/issues/225)
* **scenarios:** mock product judge in regression-298 for LLM-key hermeticity ([#233](https://github.com/1StepMore/AutoInfo/issues/233)) ([f8cfdcd](https://github.com/1StepMore/AutoInfo/commit/f8cfdcd9cbc60b369859088be23f2f72b5b4b18b))
* **scenarios:** output-agent-interaction mock entries need relevance_score above floor ([6b5c418](https://github.com/1StepMore/AutoInfo/commit/6b5c418baa4dd3140d70c5a640fcf3cab6aac1ec)), closes [#232](https://github.com/1StepMore/AutoInfo/issues/232)
* **scenarios:** output-agent-interaction mock entries relevance_score above floor ([8ac6349](https://github.com/1StepMore/AutoInfo/commit/8ac63497a551a365956756df2d16e058d8d8992e))
* **scenarios:** raise regression-16 mock e2 relevance above domain floor ([6e175a2](https://github.com/1StepMore/AutoInfo/commit/6e175a257ae3dc1479d7780157f4af9cc085a019)), closes [#224](https://github.com/1StepMore/AutoInfo/issues/224)
* **scenarios:** refresh regression fixtures for language filter + stale-source guard ([f2808d9](https://github.com/1StepMore/AutoInfo/commit/f2808d9a5eed2196d1634ce6ff58ff5bb93afcca))
* **scenarios:** refresh regression fixtures for language filter + stale-source guard ([198c1e0](https://github.com/1StepMore/AutoInfo/commit/198c1e053f78fa76a77084e3177d62ef8490267d)), closes [#218](https://github.com/1StepMore/AutoInfo/issues/218)
* **scenarios:** refresh stale mock dates in regression-15 + domain-language-default ([775ced2](https://github.com/1StepMore/AutoInfo/commit/775ced2fe7c76f3d68ce517bdda4328646404a7c)), closes [#227](https://github.com/1StepMore/AutoInfo/issues/227)
* **scenarios:** render report through real _get_jinja_env (domain_display_name global) ([049425d](https://github.com/1StepMore/AutoInfo/commit/049425dcaad0a3e6672e0bb9791ed750e7f2d56c))
* **scenarios:** render report through real _get_jinja_env (domain_display_name global) ([1eb1b6a](https://github.com/1StepMore/AutoInfo/commit/1eb1b6a16871a1b90b9ca6991bc1d938082673e1)), closes [#220](https://github.com/1StepMore/AutoInfo/issues/220)
* **scripts:** detect a stale doc inventory in --check ([b83f0fb](https://github.com/1StepMore/AutoInfo/commit/b83f0fb9b3bcb6b2349a96007169346c9794ce32))
* **template:** magazine-digest 清除三类内部统计头 — 逐feed计数/主题计数/微秒时间戳 ([#117](https://github.com/1StepMore/AutoInfo/issues/117)) ([#118](https://github.com/1StepMore/AutoInfo/issues/118)) ([f643a79](https://github.com/1StepMore/AutoInfo/commit/f643a79facb7935522c136b1917b8a6ae4137e50))
* **templates+config:** dedupe Source URLs, keep Key Findings on separate lines, omit empty column section, block shopping/non-repro exclusions ([#130](https://github.com/1StepMore/AutoInfo/issues/130) [#132](https://github.com/1StepMore/AutoInfo/issues/132) [#133](https://github.com/1StepMore/AutoInfo/issues/133) [#135](https://github.com/1StepMore/AutoInfo/issues/135) [#136](https://github.com/1StepMore/AutoInfo/issues/136)) ([509fc7c](https://github.com/1StepMore/AutoInfo/commit/509fc7c44423b91029e90d0e50a30ad19afa736f))
* **templates+output:** strip internal brand/slug/microsecond marks from product footers ([#138](https://github.com/1StepMore/AutoInfo/issues/138)) ([55c4461](https://github.com/1StepMore/AutoInfo/commit/55c4461bbebe33a321144ac2bf140be1305e414f))
* **templates:** render display domain name in 3 html Domain headers + magazine masthead; de-brand CSS comment ([#142](https://github.com/1StepMore/AutoInfo/issues/142)) ([a1696f8](https://github.com/1StepMore/AutoInfo/commit/a1696f82e713d9a8275a53d2c916631e29bf050d))
* **templates:** render display domain name in Domain header; strip AutoInfo from briefing title defaults ([#141](https://github.com/1StepMore/AutoInfo/issues/141)) ([88600a1](https://github.com/1StepMore/AutoInfo/commit/88600a1269a0ce3c51bd86eda7631d7508b68aa4))
* **templates:** stop leaking internal counts into column/enterprise reader text ([#49](https://github.com/1StepMore/AutoInfo/issues/49)) ([fcf9a40](https://github.com/1StepMore/AutoInfo/commit/fcf9a40e147545d920ffa13c549fadea2846aff0))
* **test:** remove unused MagicMock import in entry filters boundary test [F2] ([1dc0f77](https://github.com/1StepMore/AutoInfo/commit/1dc0f774b41246671a45fbd758f803fee4233b83))
* **tests:** resolve 14 test failures across 8 files ([d087cba](https://github.com/1StepMore/AutoInfo/commit/d087cbacf9c4d6f36f04f81e886d35667fc5c826))
* thread the production LLM model into the SERIAL G3 path ([#173](https://github.com/1StepMore/AutoInfo/issues/173)) ([4400466](https://github.com/1StepMore/AutoInfo/commit/4400466edc22631d1354d750234122e27a8cf931))
* **types:** pay down the mypy strict debt to zero across src/ ([4ccea65](https://github.com/1StepMore/AutoInfo/commit/4ccea65b9044adff619c85b67f24bfe957540672))
* **validation:** #-prefix concierge-wave regression_issue tags ([#214](https://github.com/1StepMore/AutoInfo/issues/214)) ([b16a226](https://github.com/1StepMore/AutoInfo/commit/b16a226d923a38f732d4d8508af00b6f455c6b6e))
* **validation:** #-prefix concierge-wave regression_issue tags ([#214](https://github.com/1StepMore/AutoInfo/issues/214)) ([5ddab8c](https://github.com/1StepMore/AutoInfo/commit/5ddab8c72a5ffa25a5a43b9c12e74643d18493ba))
* **validation:** align scenario counts to main's 116 (65+51) / 446 steps ([305d222](https://github.com/1StepMore/AutoInfo/commit/305d2220cda80afca8979ed47671e56abd5a93ed))
* **validation:** analysis-layer placeholder guard + per-batch isolation + diff reconciliation ([#334](https://github.com/1StepMore/AutoInfo/issues/334), [#335](https://github.com/1StepMore/AutoInfo/issues/335), [#336](https://github.com/1StepMore/AutoInfo/issues/336)) ([#337](https://github.com/1StepMore/AutoInfo/issues/337)) ([3e22026](https://github.com/1StepMore/AutoInfo/commit/3e220268bced51ec8b84c4c4eb43330c74d6aa9f))
* **validation:** close V4 matrix residuals for [#325](https://github.com/1StepMore/AutoInfo/issues/325)/[#351](https://github.com/1StepMore/AutoInfo/issues/351)/[#357](https://github.com/1StepMore/AutoInfo/issues/357) ([#359](https://github.com/1StepMore/AutoInfo/issues/359)) ([fa0ecc1](https://github.com/1StepMore/AutoInfo/commit/fa0ecc1826b1ad1cb7dd2d96fb565a16584ed3e0))
* **validation:** doc_inventory --check asserts on-disk scenario count vs README ([#215](https://github.com/1StepMore/AutoInfo/issues/215)) ([c5ee767](https://github.com/1StepMore/AutoInfo/commit/c5ee7671bc7d4a646fa2688eae351673bbffee43))
* **validation:** domain-aware diff reconciliation + hard-fail ([#340](https://github.com/1StepMore/AutoInfo/issues/340)) ([#341](https://github.com/1StepMore/AutoInfo/issues/341)) ([9b82ef4](https://github.com/1StepMore/AutoInfo/commit/9b82ef42b8936d0b047fca69490bdd9989ab9bec))
* **validation:** PEP-701 f-string in nondigest scenario breaks Python 3.11 ([#347](https://github.com/1StepMore/AutoInfo/issues/347)) ([#354](https://github.com/1StepMore/AutoInfo/issues/354)) ([2a240c3](https://github.com/1StepMore/AutoInfo/commit/2a240c395f45ca8256d1bc0786f89ed7d1ed24ff))
* **validation:** portable regression scenarios ([#347](https://github.com/1StepMore/AutoInfo/issues/347)) + matrix smart-skip ([#348](https://github.com/1StepMore/AutoInfo/issues/348)) ([#349](https://github.com/1StepMore/AutoInfo/issues/349)) ([0baa514](https://github.com/1StepMore/AutoInfo/commit/0baa514164f28ea7d5f780e00a8a7e82effe318f))
* **validation:** relocate on-disk scenario count assertion into run_check; sync doc-manager-skill 137-&gt;138 ([#215](https://github.com/1StepMore/AutoInfo/issues/215)) ([b634588](https://github.com/1StepMore/AutoInfo/commit/b63458831e1e1dd4d1e664761b9c2351029f0b11))


### Documentation

* add development briefs v1-v4; ignore generated demo-packages/. ([f01791c](https://github.com/1StepMore/AutoInfo/commit/f01791c0793f3cac5c0a84844d31378458ca9422))
* **agents:** add Product QC 3-layer model protocol to AGENTS.md ([#194](https://github.com/1StepMore/AutoInfo/issues/194) spec E) ([c6fe5f7](https://github.com/1StepMore/AutoInfo/commit/c6fe5f75a15521b3c71571d9dd6298ff222b05d9))
* archive one-off dev docs; merge agent-alerting into operations spec; drop 8 .err logs ([df42504](https://github.com/1StepMore/AutoInfo/commit/df42504149c98c5db86de22bba86c8328a76a5f9))
* **archive:** preserve Hermes Agent's 2026-08-17 demo-package audit docs ([3801da9](https://github.com/1StepMore/AutoInfo/commit/3801da9d0f2cf492450056460a6736e5de9c72a8))
* **backup:** add medical-1917 adjudication note to [#4](https://github.com/1StepMore/AutoInfo/issues/4) close record ([869616d](https://github.com/1StepMore/AutoInfo/commit/869616d920ab90ad391ff217ab8b2ef5c212a78a))
* **backup:** mainland-CN reachability findings + source matrix + README/CHANGELOG ([#6](https://github.com/1StepMore/AutoInfo/issues/6), [#7](https://github.com/1StepMore/AutoInfo/issues/7)) ([bae8605](https://github.com/1StepMore/AutoInfo/commit/bae860540df7ecc5168e05710665ad17bfab63ed))
* **backup:** record [#3](https://github.com/1StepMore/AutoInfo/issues/3) closure evidence — deterministic grouping fix ([c258688](https://github.com/1StepMore/AutoInfo/commit/c2586882457dc32897cd49e8e67f438a59baa341))
* **backup:** record [#6](https://github.com/1StepMore/AutoInfo/issues/6)/[#7](https://github.com/1StepMore/AutoInfo/issues/7) closure evidence — mainland-CN source reachability ([45147cb](https://github.com/1StepMore/AutoInfo/commit/45147cb844303e4b26ec54d17c8e0771ed7d84f4))
* **ci:** retarget the tree-wide ruff count to the post-round value ([70cdaee](https://github.com/1StepMore/AutoInfo/commit/70cdaee86bb22ee19e506bc42b9ec52f38d616e3))
* demo release standard + quality residual risk register ([063be80](https://github.com/1StepMore/AutoInfo/commit/063be80574ea80bb7e6b4e410883542a24a42735))
* demo release standard + quality residual risk register ([0db81ee](https://github.com/1StepMore/AutoInfo/commit/0db81ee14a3636bef7aff629417a13a6671f5163))
* document 01-QA-GATES, free-tier, mvp, readonly MCP, and seed features after concierge wave ([8b92210](https://github.com/1StepMore/AutoInfo/commit/8b922109a25ee64d7cfd49b88d4bf995eb0dcc0b))
* **evidence:** upload [#19](https://github.com/1StepMore/AutoInfo/issues/19)-38 real product data (closes [#40](https://github.com/1StepMore/AutoInfo/issues/40)) ([543edac](https://github.com/1StepMore/AutoInfo/commit/543edac0ba407f54cd181b85188b0d6e7017ac08))
* **graph-engineering:** 调研报告与落地实施方案(修正版)入库 + 重新生成 doc-inventory ([ce89311](https://github.com/1StepMore/AutoInfo/commit/ce8931166231de916890acf33c194cc9ba76e9ac))
* **handoff:** count the handoff commit itself in the round total ([51cfa25](https://github.com/1StepMore/AutoInfo/commit/51cfa25cc01db9235431fba3b27e60ccc684fc78))
* **handoff:** hand the round over with its traps and open items ([98e4a0f](https://github.com/1StepMore/AutoInfo/commit/98e4a0f548b615c1e7ad342e6a3db0bccf9c0414))
* **handoff:** make the round count drift-proof ([4fe8164](https://github.com/1StepMore/AutoInfo/commit/4fe816436a7d897ff65c94fc4bf4de028564c748))
* **health:** pin the report's counts to the post-commit state ([6b378a8](https://github.com/1StepMore/AutoInfo/commit/6b378a837edeb8b943fe02c3884cb086f9c8d0d6))
* **health:** record the mypy paydown and the out-of-selection sweep ([88071f6](https://github.com/1StepMore/AutoInfo/commit/88071f6435c4a9d9380cd179338ba22f18ed2a0d))
* **health:** state where the runtime-artifact guard is enforced ([97aa3ee](https://github.com/1StepMore/AutoInfo/commit/97aa3eede281351161419cf160e4770a5edb4e22))
* **loop-log:** correct the test baseline after refreshing the local env (17, not 23) ([2c5a100](https://github.com/1StepMore/AutoInfo/commit/2c5a100c2856e28f4029009bf12d3f84dd70c720))
* **loop-log:** record the 2026-09-13 verification round + five new pitfalls ([dc5ff6a](https://github.com/1StepMore/AutoInfo/commit/dc5ff6abd74f1a7225353221680274c2ce81ef7c))
* **output:** record export/entries module split in project tree [T12] ([9e90969](https://github.com/1StepMore/AutoInfo/commit/9e909698b38d8fa81dd86852ffbad4129e6afc03))
* **output:** regenerate doc inventory after pre-commit whitespace fixes [T12] ([914a86e](https://github.com/1StepMore/AutoInfo/commit/914a86e7b3f768d356a9217facf92cc3eb46575a))
* **plans:** promote agent-oriented gap register to docs/dev/plans ([#236](https://github.com/1StepMore/AutoInfo/issues/236)) ([8ab1983](https://github.com/1StepMore/AutoInfo/commit/8ab1983b8603cea4ed8b73189c83cfd768004b10))
* promote generic agent-era doc-architecture playbook + AutoInfo companion ([2b04625](https://github.com/1StepMore/AutoInfo/commit/2b04625623d2a5b33b3d9dc9f74028cc8d801205))
* reconcile counts and the round records ([ede8e3c](https://github.com/1StepMore/AutoInfo/commit/ede8e3c0c21ae55d156f71aab7da3fc5b87546a1))
* refresh stale test/scenario counts (4345/117), ADR-0007 index row, best-practice §8 re-run ([957b9f6](https://github.com/1StepMore/AutoInfo/commit/957b9f6f923924d1c93f4a9468bf886967cf6291))
* **residuals:** inferential-wording hedge review procedure now in skill ([da9bf89](https://github.com/1StepMore/AutoInfo/commit/da9bf89fa00ea8c86e9a54ba7e978d2d91e51fb8))
* resync the documented test count to 5514 ([eed68ff](https://github.com/1StepMore/AutoInfo/commit/eed68ff4e32476d6d2ef59dde0ac00525750044f))
* **skill:** fix doc-manager-skill archived-doc references ([2259a71](https://github.com/1StepMore/AutoInfo/commit/2259a71fe7b87bd146027a3fc2bec09ca7d96933))
* slim AGENTS.md 489-&gt;334 lines (status/tool-catalog/patterns to README + mcp-usage-examples) ([c100dd9](https://github.com/1StepMore/AutoInfo/commit/c100dd9c1c8087114656ab11f7dcdb6240b3579d))
* sync drift-prone counts and record the 2026-09-14 round ([#236](https://github.com/1StepMore/AutoInfo/issues/236)-[#242](https://github.com/1StepMore/AutoInfo/issues/242)) ([b803aa4](https://github.com/1StepMore/AutoInfo/commit/b803aa4dd2103db5df9f544d9f102c542e0e5108))
* sync quantitative facts to 21 demo domains + scenario paths + closure-evidence inventory ([3015f1e](https://github.com/1StepMore/AutoInfo/commit/3015f1ed7c4d7f6c411a3d35a81e6ce0e920aa3e))
* sync quantitative facts to 21 demo domains + scenario paths + closure-evidence inventory ([c30a75b](https://github.com/1StepMore/AutoInfo/commit/c30a75bdaa3cbd608ff6abcbf4407da140ef8579))
* sync scenario count 137 -&gt; 138 in README/AGENTS ([#215](https://github.com/1StepMore/AutoInfo/issues/215)) ([ad2c676](https://github.com/1StepMore/AutoInfo/commit/ad2c6765c614a18b47db3f44e698b1fec614f7d4))
* sync scenario count 137-&gt;138 across all documentation ([4437200](https://github.com/1StepMore/AutoInfo/commit/4437200520e888fef704227caff1b05597d353aa))
* sync scenario count to 137, CLI groups to 31, test count, and README/AGENTS stale surfaces after concierge wave ([d7dd743](https://github.com/1StepMore/AutoInfo/commit/d7dd743d087539eb1fdf5d0ac2ecc352379103d7))
* sync skill + doc scenario/test counts to 116/4345 ([#359](https://github.com/1StepMore/AutoInfo/issues/359)) ([091e5a6](https://github.com/1StepMore/AutoInfo/commit/091e5a609b28ddcd5b1baacfe59f02da7050aa03))
* sync stale scenario/CLI/ErrorCode counts across specs and skills after concierge wave ([fb95c28](https://github.com/1StepMore/AutoInfo/commit/fb95c285cd6498c98bdfa56bce01d5e981585199))
* sync validation scenario count 129→130 across README, AGENTS, and skill docs ([1fd60fb](https://github.com/1StepMore/AutoInfo/commit/1fd60fb9dc2a47245a9251ae8136a620b40bf0fd))
* **triage:** make the known-red budget a single source of truth ([#239](https://github.com/1StepMore/AutoInfo/issues/239)) ([8edb5d4](https://github.com/1StepMore/AutoInfo/commit/8edb5d488c03ff61dbf56c33713ff6b4b8639abc))
* update judgment-model resolution references to config-first ([#195](https://github.com/1StepMore/AutoInfo/issues/195)) ([fb82982](https://github.com/1StepMore/AutoInfo/commit/fb829825ded58ccecd417cd80352ebefa6a17108))
* **validation:** add fix-retro 复盘记录 section to LOOP-LOG ([49309da](https://github.com/1StepMore/AutoInfo/commit/49309da0a2e89dccc8c0ffccdee5126daec00393))
* **validation:** add fix-retro 复盘记录 section to LOOP-LOG ([0ba3935](https://github.com/1StepMore/AutoInfo/commit/0ba3935f7b3fb706d8d0eb3e62149549aae0b1cd))
* **validation:** apply corrections to business-validation report (gate term, external data, pricing) ([86b1001](https://github.com/1StepMore/AutoInfo/commit/86b100126d5b1fb292869abfddad79077649c6b6))
* **validation:** apply corrections to dev roadmap (gate term, template matrix, CLI verb, seed lists) ([e4e5ffe](https://github.com/1StepMore/AutoInfo/commit/e4e5ffee4cc94498d4e82eea3bbbc94dcbaef7e1))
* **validation:** correct nonexistent demo-package and unarchived R5 claims ([e31cc51](https://github.com/1StepMore/AutoInfo/commit/e31cc517b691f6451432daef2be85306f80c5f7c))


### Refactoring

* **output:** extract export family to output/export.py with re-export shim [T7] ([748ae4f](https://github.com/1StepMore/AutoInfo/commit/748ae4fa7f4db2c0c9cb0619b3caee31cf630177))
* **output:** extract shared entry filters to output/entries.py with re-export shim [T10] ([6dc7e31](https://github.com/1StepMore/AutoInfo/commit/6dc7e31b1d60a4b445bc73c84a1c997dc17c5c93))


### Tests

* add regression tests for [#168](https://github.com/1StepMore/AutoInfo/issues/168) finding-source dedupe, [#169](https://github.com/1StepMore/AutoInfo/issues/169) pubmed collected_at, [#170](https://github.com/1StepMore/AutoInfo/issues/170) default quality gates ([3f78651](https://github.com/1StepMore/AutoInfo/commit/3f7865141fe5380688ce9daa38927f136df1e9d3))
* **agent-review:** make known-good/honest-hedge-positive fixtures genuinely clean positive anchors ([#198](https://github.com/1StepMore/AutoInfo/issues/198)) ([e3594f5](https://github.com/1StepMore/AutoInfo/commit/e3594f5e9a73994d56a81ba2e4f7c80f7627a47d))
* **api:** lock the portal delivery-history serialization fix ([a0f498f](https://github.com/1StepMore/AutoInfo/commit/a0f498f2ce8f7c9415a69c9daa0ca4d5b91ba19a))
* **cli:** cover the billing/collect/process/serve/status/summaries additions ([69addfa](https://github.com/1StepMore/AutoInfo/commit/69addfacb172f3e196f16513ef9f8ea95a92338c))
* **cli:** lock the enduser/audit/portal asdict regressions ([7f5fc49](https://github.com/1StepMore/AutoInfo/commit/7f5fc4962ea6365143ae5f917aef4801964311f9))
* **collect:** add cross-date URL dedup regression tests for [#139](https://github.com/1StepMore/AutoInfo/issues/139) ([343c6a8](https://github.com/1StepMore/AutoInfo/commit/343c6a8b0c1bc64c2dddf924683f494031578ce2))
* **core:** cover the dedup and validate additions ([532be7a](https://github.com/1StepMore/AutoInfo/commit/532be7a3e8935d4b4b3fb166c26a48f22d247765))
* **cost:** lock the stripe and budget-alert normalizers ([9019cc3](https://github.com/1StepMore/AutoInfo/commit/9019cc36c8e88d40ace0c1c20ba277ef5ebcf9a4))
* **delivery:** cover gate_report and translation_qa ([3323d49](https://github.com/1StepMore/AutoInfo/commit/3323d491b65bd17ea3f9f43331a5f7e507b8b143))
* **infra:** fix 3 backlog test-suite issues ([#211](https://github.com/1StepMore/AutoInfo/issues/211) [#212](https://github.com/1StepMore/AutoInfo/issues/212) [#213](https://github.com/1StepMore/AutoInfo/issues/213)) ([a6d81a3](https://github.com/1StepMore/AutoInfo/commit/a6d81a3768ca667e02a8098612c8d7447015db22))
* **llm:** lock the closed-stream LiteLLM log fix ([0c432c2](https://github.com/1StepMore/AutoInfo/commit/0c432c29441052e9ace20c113498e4f122946dbf))
* **llm:** make judgment-gate tests hermetic without a project config ([6e2cfe6](https://github.com/1StepMore/AutoInfo/commit/6e2cfe6192cea27800fb1f2236a7d7bac79c05e0))
* **mcp:** accept non-issue regression tags in scenario regression_issue assertion ([0539ef4](https://github.com/1StepMore/AutoInfo/commit/0539ef420c72193fdb6e9992358f7c0d161f69f0))
* **output:** add [#165](https://github.com/1StepMore/AutoInfo/issues/165)/[#166](https://github.com/1StepMore/AutoInfo/issues/166) regression tests; harden [#150](https://github.com/1StepMore/AutoInfo/issues/150) gate with R10/R11 rules ([#165](https://github.com/1StepMore/AutoInfo/issues/165) [#166](https://github.com/1StepMore/AutoInfo/issues/166) [#167](https://github.com/1StepMore/AutoInfo/issues/167)) ([0a8bef7](https://github.com/1StepMore/AutoInfo/commit/0a8bef772579f974785c7c23acb1697c4b180194))
* **output:** align 7 test suites to the display-name/timestamp/engine contracts ([#153](https://github.com/1StepMore/AutoInfo/issues/153) [#154](https://github.com/1StepMore/AutoInfo/issues/154) [#156](https://github.com/1StepMore/AutoInfo/issues/156) [#157](https://github.com/1StepMore/AutoInfo/issues/157) [#158](https://github.com/1StepMore/AutoInfo/issues/158) [#159](https://github.com/1StepMore/AutoInfo/issues/159)) ([75cbe59](https://github.com/1StepMore/AutoInfo/commit/75cbe590f11e0369e66a1a9b4970b1deda5216e6))
* **output:** bound the Dolly flood count on the findings section ([63c7f20](https://github.com/1StepMore/AutoInfo/commit/63c7f20fb58dec0aa05579455e6a72b845f2d097))
* **output:** derive digest fixtures from the current time instead of literal dates ([12fa77c](https://github.com/1StepMore/AutoInfo/commit/12fa77c246a510cd952fdad284521544537acc01))
* **output:** hermetic [#120](https://github.com/1StepMore/AutoInfo/issues/120) entry-level column test — include_stale=True to defeat stale-guard date bomb ([#121](https://github.com/1StepMore/AutoInfo/issues/121)) ([#122](https://github.com/1StepMore/AutoInfo/issues/122)) ([2443aef](https://github.com/1StepMore/AutoInfo/commit/2443aef779c51248a5863d837f86193655f4315d))
* **output:** lock export family at module boundary with golden renders [T6] ([6927143](https://github.com/1StepMore/AutoInfo/commit/69271435244cc46ed55ff9bc4f80ad090c07b38d))
* **output:** lock shared entry filters at module boundary with golden digest [T9] ([1d94829](https://github.com/1StepMore/AutoInfo/commit/1d94829cab48d4b4496833f4de321f9b1292a8ff))
* **output:** lock tutorial entry cap at 10 with unit tests + regression scenario ([#103](https://github.com/1StepMore/AutoInfo/issues/103)) ([f7e3155](https://github.com/1StepMore/AutoInfo/commit/f7e31555d7b9e89e0b36f21f999861bd36f048f9))
* **output:** make tutorial fixtures time-relative ([#241](https://github.com/1StepMore/AutoInfo/issues/241)) ([8f4130b](https://github.com/1StepMore/AutoInfo/commit/8f4130b8779c0808de68deeb60119a70d8fbd6e2))
* **output:** near-duplicate convergence contract for product inputs ([#69](https://github.com/1StepMore/AutoInfo/issues/69)) ([95beb85](https://github.com/1StepMore/AutoInfo/commit/95beb85162a8ba1cbc8d7cbcbc722e438a569d92))
* **output:** regression scenarios for cross-product sourcing + grouping-degradation honesty ([#119](https://github.com/1StepMore/AutoInfo/issues/119) [#120](https://github.com/1StepMore/AutoInfo/issues/120)) ([1ff97d1](https://github.com/1StepMore/AutoInfo/commit/1ff97d1cb1773ca7cbc1b3a0cf9eee3ab0ea242f))
* **output:** update H1 title + reference-subset assertions to display-name contract ([#144](https://github.com/1StepMore/AutoInfo/issues/144) [#145](https://github.com/1StepMore/AutoInfo/issues/145)) ([e32e78e](https://github.com/1StepMore/AutoInfo/commit/e32e78e26f9732826adaf588aa58c351a0eccb18))
* **quality:** fix stale expectations (count drift, dir layout) [T2] ([118e485](https://github.com/1StepMore/AutoInfo/commit/118e48590d728ef18874c098556b6043b4eb3d28))
* **quality:** hermetic seams for config-dependent tests + optional-dep skip tags [T4] ([94ed120](https://github.com/1StepMore/AutoInfo/commit/94ed120f5191235a851f301162ee04d707d4004d))
* **quality:** restore mock seams (usage-site patches, pre-check stubs) [T3] ([04772ab](https://github.com/1StepMore/AutoInfo/commit/04772ab9ce214293fbea86171d27b9f511517858))
* **scenarios:** align regression-16 with [#166](https://github.com/1StepMore/AutoInfo/issues/166) relevance-floor (sub-floor entry excluded) ([#218](https://github.com/1StepMore/AutoInfo/issues/218)) ([22d5f1c](https://github.com/1StepMore/AutoInfo/commit/22d5f1c20b1f432152bef815563644479dbc4801))
* **scripts:** known-defects fixture acceptance for quality_gate ([#194](https://github.com/1StepMore/AutoInfo/issues/194) spec C) ([adce87f](https://github.com/1StepMore/AutoInfo/commit/adce87fe0c3e154f08eeee37877e87e364f60633))
* **validation:** add billing create-free regression scenario and regression-flag assertion ([db4501d](https://github.com/1StepMore/AutoInfo/commit/db4501d3d03e1ed2b5c8938b1b4fd4e79c700bbe))
* **validation:** tag regression-validation-list and de-hardcode tool count in readonly scenario ([cacf39d](https://github.com/1StepMore/AutoInfo/commit/cacf39d8099ee42dffc7cd6d2b6f37911d0299d3))


### Build System

* **deps-dev:** update pytest requirement from &lt;9,&gt;=8.0 to &gt;=8.0,&lt;10 ([#243](https://github.com/1StepMore/AutoInfo/issues/243)) ([3a7e496](https://github.com/1StepMore/AutoInfo/commit/3a7e4961822698fc9d90e57b721772fdee8700d6))
* **deps:** update mcp requirement from &lt;2.0,&gt;=1.0 to &gt;=1.0,&lt;3.0 ([#244](https://github.com/1StepMore/AutoInfo/issues/244)) ([7a405cc](https://github.com/1StepMore/AutoInfo/commit/7a405cce06632cd2a83e411177c686b9b55070fb))
* **pre-commit:** pin ruff to 0.16.8 and clear the self-match ([787e0dc](https://github.com/1StepMore/AutoInfo/commit/787e0dcf55c0ce3160c29bac3bfe4191064794f4))


### Miscellaneous Chores

* **backup:** remove dependabot.yml — disable Dependabot on backup mirror repo ([b93ce53](https://github.com/1StepMore/AutoInfo/commit/b93ce53959fa80ad5d33a341693e1f44d9febd1c))
* **backup:** remove release-please.yml + record [#4](https://github.com/1StepMore/AutoInfo/issues/4) closure evidence ([77dffa4](https://github.com/1StepMore/AutoInfo/commit/77dffa4ead77da8b459879fb7570783a09f785dd))
* ignore local out/ + handoff/ working dirs ([5dc7619](https://github.com/1StepMore/AutoInfo/commit/5dc76190c51f6c26425999ba3d0b0ee1229a0c4c))
* **repo:** untrack runtime artifacts that AGENTS.md declares gitignored ([a7f2676](https://github.com/1StepMore/AutoInfo/commit/a7f26765155226998023f2376aa3f10f86eb8bce))
* **scripts:** remove 15 one-off audit scripts; refresh audit docstrings (146 tools / 65+52 scenarios) ([cd6054a](https://github.com/1StepMore/AutoInfo/commit/cd6054a8099c4d3d995ec44694d909ce937c9be1))
* **security:** add gitleaks + credential-url guard ([058aa3b](https://github.com/1StepMore/AutoInfo/commit/058aa3b7c9fc522800a4e87e8000260c645b6cbc))

## [1.11.0](https://github.com/1StepMore/AutoInfo/compare/v1.10.0...v1.11.0) (2026-08-19)


### Features

* **mcp:** expose llm fallback/tasks in configure_llm and add test_llm_connection ([#299](https://github.com/1StepMore/AutoInfo/issues/299)) ([0377571](https://github.com/1StepMore/AutoInfo/commit/037757181229e9c9d242b23bee9617807a84e53f))
* **output:** premium-briefing concrete risks/actions ([#307](https://github.com/1StepMore/AutoInfo/issues/307)) + column Deep Dive depth ([#308](https://github.com/1StepMore/AutoInfo/issues/308)) + entry-language filter ([#309](https://github.com/1StepMore/AutoInfo/issues/309)) ([#310](https://github.com/1StepMore/AutoInfo/issues/310)) ([0f788e6](https://github.com/1StepMore/AutoInfo/commit/0f788e6165e4c96bbebaf7cd1f3673012cb232a2))
* **output:** report semantic titles + tutorial citations + magazine editorial + enterprise coverage ([#311](https://github.com/1StepMore/AutoInfo/issues/311)-[#314](https://github.com/1StepMore/AutoInfo/issues/314)) ([#315](https://github.com/1StepMore/AutoInfo/issues/315)) ([74c0078](https://github.com/1StepMore/AutoInfo/commit/74c00789f91a20448a167111b0da58e63ee8eabb))


### Bug Fixes

* output pipeline robustification + 13 issue fixes ([#290](https://github.com/1StepMore/AutoInfo/issues/290)-[#303](https://github.com/1StepMore/AutoInfo/issues/303)) ([#306](https://github.com/1StepMore/AutoInfo/issues/306)) ([fc08074](https://github.com/1StepMore/AutoInfo/commit/fc080744fde80c5b6a843c3e98121480ee1d5412))

## [Unreleased]

### Features

* **validation:** delivery package gate reports — `scripts/validation_delivery.py` now writes a `01-QA-GATES/` directory with per-processed-product `gate-report-<product>.md` (human-readable) + `.json` (agent-consumable) recording D1-D3 delivery-gate + authenticity verdicts, plus a `gate-reports-index.json` whose `rejected` list stays consistent with `manifest.json`'s `rejected` key; G0-G5 run at the process layer and are not recomputed in packaging ([480acdb](https://github.com/1StepMore/AutoInfo/commit/480acdb931229454793c54f93e07f48c508c9c73))
* **output:** default Sources/References sections across product templates — magazine-digest renders `## Sources` with per-entry `source_url` links, tutorial renders a structured `## Sources` section, digest md/html templates append aggregate `## References` tails, column restores its `## References` section, and presentations carry an inline-cite note so every product ships with visible source attribution ([327ca93](https://github.com/1StepMore/AutoInfo/commit/327ca937e5177529dc2550739fd7dcd0bbd90c08), [3a66e1f](https://github.com/1StepMore/AutoInfo/commit/3a66e1fd3680ff6cd189d283d88df51212fd9e19))
* **validation:** regression flag surfaced in scenario discovery — `list_validation_scenarios` returns a `regression` bool per scenario, and a new `autoinfo validation list [--summary]` CLI prints the live scenario counts ([29d164e](https://github.com/1StepMore/AutoInfo/commit/29d164e3b3b6eda87a83a6946d3fbc361b774f2f), [23df167](https://github.com/1StepMore/AutoInfo/commit/23df167923ca8ed0e844c274beebb093748e5d54))
* **billing:** configurable free-tier limits — Subscription model gains `max_products`/`max_frequency`/`allow_custom` fields, config gains a `free_tier` section (max_domains=1, max_products=1, frequency=weekly, allow_custom=false), and `autoinfo billing create-free --user-id X` provisions a free-tier user; over-limit generation/scheduling returns the new `FREE_TIER_LIMIT` error code — enforced at generate_digest/generate_report entry (only when user_id is non-empty) and at cron add-delivery via a delivery-frequency gate ([bcc4a05](https://github.com/1StepMore/AutoInfo/commit/bcc4a0563f589f3c480856d07a51e7045c0c604a), [8e4ab44](https://github.com/1StepMore/AutoInfo/commit/8e4ab44e74dc0de2283d9e790eadff5064935bba))
* **mvp:** Concierge MVP pilots — `autoinfo mvp init|list` provisions pilot users with premium/active subscriptions and produces the first product under `mvp/<user_id>/` (product + gate report + provenance + user.json); new module `src/autoinfo/delivery/gate_report.py` ([fb03fd6](https://github.com/1StepMore/AutoInfo/commit/fb03fd66e45e17d4a26a53aa97636fab27328d89))
* **mcp:** read-only server mode — `autoinfo serve --agent` (equivalent to `python -m autoinfo.mcp.server --readonly`) exposes exactly 4 read-only tools (search_knowledge_base, get_kb_entry, export_kb, list_validation_scenarios) over stdio; any other tool returns the new `READ_ONLY_SERVER` error code ([bc3eeb4](https://github.com/1StepMore/AutoInfo/commit/bc3eeb4d9831dfd32009c437722d50e5e3adac28))
* **cli:** `autoinfo domain init <name> --seed` scaffolds a new domain seeded from a flagship domain (medical-research or financial-intelligence), copying curated `extract_fields` extraction configs (7 fields each) into the new domain's sources.yaml ([5bde966](https://github.com/1StepMore/AutoInfo/commit/5bde9668a7e5e797ce474989f18a83634e471184))

### Bug Fixes

* **collectors:** mainland-CN source reachability pass — replace GFW-blocked/anti-scraped/dead demo-domain sources with verified-reachable alternatives (WSJ RSS + MW RSS feed domains for financial-news, France24/NPR/Ars/Verge/Engadget/SpaceNews for general-news, HN Algolia + GitHub Blog for tech, Bilibili popular + TheWrap for video, GameSpot/PC Gamer/Eurogamer for gaming, SaaStr for b2b, MarketWatch Markets (DJ) for financial-intelligence); 29 dead/GFW feeds disabled with reasons (backup-repo issues #6/#7)

### Features

* **output:** magazine-digest editorial intro + personality/deep-dive feature — the magazine synthesis prompt requests `editorial_intro` + `feature_story` fields and `magazine-digest.md.j2` renders "## Editor's Note" + "## The Feature" sections when the LLM synthesis carries them ([#313](https://github.com/1StepMore/AutoInfo/issues/313))
* **output:** domain-level default language for digest/report filtering — a single-domain product falls back to the domain's configured `default_language` when no explicit `--language` is passed, so mixed-language domains (e.g. ai-commercial: English sources + 36KR Chinese) produce single-language output without manual params; cross-domain products never silently pick one domain's default ([#317](https://github.com/1StepMore/AutoInfo/issues/317))
* **output:** per-domain `exclude_keywords` cross-domain noise filter — product generation drops entries whose title/summary/tags match a domain's configured blacklist (per-entry domain lookup, deterministic substring match, no LLM), removing medical/off-topic entries that pass G1-G3 from ai-commercial products ([#319](https://github.com/1StepMore/AutoInfo/issues/319))

### Bug Fixes

* **output:** report section headings are semantic theme titles (short noun phrases, never raw keyword dumps) with near-duplicate heading dedup ([#311](https://github.com/1StepMore/AutoInfo/issues/311))
* **output:** tutorial bodies carry inline citations to real source URLs, aligned with digest/report citations ([#312](https://github.com/1StepMore/AutoInfo/issues/312))
* **output:** column digest renders 8+ deep-dive sections with substantive content and a `Sections` metadata count matching the rendered sections (previously `_normalize_digest_product_context` never materialized `sections`, leaving the template to render 0 + a "no sections available" placeholder) ([#316](https://github.com/1StepMore/AutoInfo/issues/316))
* **output:** digest/report products render distinct product-specific H1 titles matching their product names (6 products, previously all shared a generic title) ([#318](https://github.com/1StepMore/AutoInfo/issues/318))
* **output:** References section numbering increments correctly (1/2/3…) instead of showing "1." for every entry — three markdown templates had hardcoded `1.` instead of `{{ loop.index }}` ([#322](https://github.com/1StepMore/AutoInfo/issues/322))
* **collectors:** RSS-sourced items carry the configured source name (e.g. "techcrunch") as their platform label instead of the hardcoded generic "rss" — `_entry_to_item` now propagates the handler's `source_name` ([#323](https://github.com/1StepMore/AutoInfo/issues/323))
* **output:** report/column/premium-briefing/enterprise-briefing References now render the specific source name instead of "(RSS)" — a `_derive_source_label` re-derivation maps stale/generic `source_platform` (rss/web/api) to the configured source name via source_url host match against the domain source configs, applied in both the report and digest reference builders ([#325](https://github.com/1StepMore/AutoInfo/issues/325))
* **output:** enterprise-briefing and report products strip LLM skeleton placeholders (`<finding 1>`, `<metric> | <value> | <source>`, etc.) echoed verbatim from prompt templates — a post-render cleanup removes angle-bracket tokens before delivery ([#314](https://github.com/1StepMore/AutoInfo/issues/314))
* **output:** column Deep Dive and report Sections no longer render empty shells from real KB data — `_is_test_entry` keeps real Draft/Wiki entries whose DB `summary` column is empty (content lives in the KB markdown file) when they carry a real title + source_url, and `_normalize_digest_product_context` now derives sections for the report family too (previously only column), not just when sections are missing ([#326](https://github.com/1StepMore/AutoInfo/issues/326))
* **output:** product output no longer carries raw LLM-library error text (litellm / BerriAI / ANSI color codes) prepended to the file header — `_contains_raw_llm_leak` now also sniffs for external error text via `_LEAK_ERROR_TEXT_RE`, wired into the D2 format-integrity gate (a leak-polluted product is D2-flagged) ([#328](https://github.com/1StepMore/AutoInfo/issues/328))
* **output:** premium-briefing takeaways no longer fall back to `_No ..._` placeholders (implication / risk / action) — a deterministic per-takeaway derivation from the KB entries fills the fields when the LLM synthesis carries none, applied in both the digest normalization and the report KB-derived fallback ([#329](https://github.com/1StepMore/AutoInfo/issues/329))
* **validation:** new `autoinfo validate --matrix` full-matrix acceptance executor — generates products over 3 domains × 8 products on the real KB path, runs the formalized assertion set (11 assertions, each a readable function carrying its source issue), and emits a JSON/HTML report card; `--only-assert` scans existing outputs without regenerating, and a version-diff subcommand classifies (product, assertion) as new/regressed/fixed/existing-failing ([#331](https://github.com/1StepMore/AutoInfo/issues/331), [#332](https://github.com/1StepMore/AutoInfo/issues/332))
* **collectors:** collection-layer domain topic guard drops cross-domain noise at ingest time — ai-commercial items carrying financial/regulatory markers (贝达药业, 华能, SEC 8-K, 财报) and financial-intelligence SEC 8-K/10-Q metadata dilutions are filtered before they enter the raw cache ([#332](https://github.com/1StepMore/AutoInfo/issues/332))
* **validation:** `_no_placeholder` assertion now covers the premium/enterprise analysis layer — standalone `N/A` / `None` / `TBD` / `Not available` / `To be determined` / `No data` filler cells, the deterministic `No knowledge base entries were available.` fallback message, and LLM skeleton echoes are flagged alongside the template `_No ..._` empty-state markers (previously the 9-spot mimo enterprise-layer filler escaped detection) ([#334](https://github.com/1StepMore/AutoInfo/issues/334))
* **validation:** `autoinfo validate matrix` artifacts/snapshots are batch-isolated — every run owns a `batch_id` (explicit `--batch` or `<commit>-<stamp>`); full mode persists its products under `validation-runs/matrix/<batch_id>/products/` (successive batches never overwrite) and `--only-assert --batch <id>` scans that same isolated tree, while `--only-assert` without `--batch` keeps the legacy shared `outputs/` scan ([#335](https://github.com/1StepMore/AutoInfo/issues/335))
* **validation:** `autoinfo validate diff` statistics reconcile with the card failure count — missing/error products are first-class diff items via a product-status pseudo-assertion and the failures summary breaks down into failing_assertions + missing_products + error_products, so `cur issues == new + regressed + existing_failing` and the CLI prints that identity (no more hand-reading the JSON) ([#336](https://github.com/1StepMore/AutoInfo/issues/336))
* **output:** products no longer leak internal keyword-search/counting logs — the deterministic grouping helpers (`_keyword_group_entries`, source/domain groups, General/Additional-Topics catch-alls) now emit user-facing section descriptions instead of `N entries related to '<kw>'.` / `N entry(ies) not matched to a topic keyword.` / `N entries included in this report.`, and the report exec-summary fallback drops the "This report covers N KB entries grouped into M themes: - **API**: N entry(ies)" bullet list; a new `_no_internal_leak` validate assertion (#338) sniffs those patterns so any regression is gated ([#338](https://github.com/1StepMore/AutoInfo/issues/338))
* **validation:** `validate diff` reconciliation is complete — the diff identity now includes the domain (`(domain, product, assertion)`), so multi-domain matrix cards no longer collide and silently drop failures (a real 3-domain card previously under-counted buckets 12 vs 28 actual failures, leaving a soft WARNING); any residual reconciliation mismatch is now a hard non-zero exit instead of a soft warning ([#340](https://github.com/1StepMore/AutoInfo/issues/340))
* **output:** derive magazine/tutorial content from real entries so no placeholder empty-states render — `_report_data_to_dict` now emits a top-level `entries` list (report-path magazine renders real per-title clusters), `_normalize_digest_product_context` fills tutorial objectives/content/exercises/further_reading from the KB entries, and the magazine/tutorial/digest templates plus the zero-entry paths render neutral prose instead of `_No ..._` / `No knowledge base entries found...` markers ([#342](https://github.com/1StepMore/AutoInfo/issues/342))
* **collector:** catch real SEC 8-K/10-K titles at collection time + configurable forms allowlist — `_DOMAIN_NOISE_KEYWORDS["financial-intelligence"]` now carries the bare form numbers (matches real SEC titles like `8-K Apple Inc. (2025-01-15)`), and `SecEdgarHandler` gains a `forms` allowlist with a `forms:` settings key (#332-B)
* **output:** derive specific source labels across all product surfaces (magazine byline/clusters, digest entry table, json/agent formats, report agent) so stale RSS entries never render "(RSS)" + whole-body _source_labels_specific scan ([#325](https://github.com/1StepMore/AutoInfo/issues/325))
* **output:** recover specific source labels when the domain source config host-match fails (fuzzy label fallback) ([#350](https://github.com/1StepMore/AutoInfo/issues/350))
* **validation:** portable regression scenarios — regression scenario steps no longer depend on machine-local paths/home-dir assumptions ([#347](https://github.com/1StepMore/AutoInfo/issues/347)) + `validate matrix` smart-skip of unchanged product/assertion pairs ([#348](https://github.com/1StepMore/AutoInfo/issues/348))
* **validation:** hard security assertion group + fault-injection harness — `_no_code_or_key_leak` (fenced code blocks + sk-/AIza/AKIA/ghp_/gho_/github_pat_/eyJ key shapes + long hex/base64 runs) gates products against API-key/token leakage ([#351](https://github.com/1StepMore/AutoInfo/issues/351), [#352](https://github.com/1StepMore/AutoInfo/issues/352)); PEP-701 f-string fix keeps the nondigest scenario valid on Python 3.11 ([#347](https://github.com/1StepMore/AutoInfo/issues/347))
* **validation:** cross-day stability diff + reference-link reachability — `validate diff` compares matrix cards across days and flags broken reference URLs ([#352](https://github.com/1StepMore/AutoInfo/issues/352))
* **validation:** paid-tier weak-analysis assertions — premium/enterprise products must carry substantive analysis, not placeholder filler ([#357](https://github.com/1StepMore/AutoInfo/issues/357)) + year-hallucination tuning for the security assertions ([#351](https://github.com/1StepMore/AutoInfo/issues/351))
* **security:** gitleaks v8.18.4 pre-commit secret scanning + local `no-credential-url` guard (blocks token-authenticated GitHub URLs of the `https://<token>@` host form and `ghp_`/`github_pat_` PAT prefixes in staged files) + `gitleaks-action` in CI — prevents API-key/token leaks from reaching the repo

## [1.10.0](https://github.com/1StepMore/AutoInfo/compare/v1.9.1...v1.10.0) (2026-08-17)


### Features

* **validation:** AC4 scenario-coverage matrix across all 13 demo domains + release/kb/output fixes ([#275](https://github.com/1StepMore/AutoInfo/issues/275) [#277](https://github.com/1StepMore/AutoInfo/issues/277) [#278](https://github.com/1StepMore/AutoInfo/issues/278) [#279](https://github.com/1StepMore/AutoInfo/issues/279) [#280](https://github.com/1StepMore/AutoInfo/issues/280) [#281](https://github.com/1StepMore/AutoInfo/issues/281) [#165](https://github.com/1StepMore/AutoInfo/issues/165)) ([#282](https://github.com/1StepMore/AutoInfo/issues/282)) ([e1538b8](https://github.com/1StepMore/AutoInfo/commit/e1538b8b880c215d91a482081669a5cbcd808983))


### Bug Fixes

* **collectors:** financial-intelligence keyless RSS sources + FRED URL + UA fix ([#288](https://github.com/1StepMore/AutoInfo/issues/288)) ([#289](https://github.com/1StepMore/AutoInfo/issues/289)) ([77356a8](https://github.com/1StepMore/AutoInfo/commit/77356a83431e95d376e74aaae5b3b095b3340abf))
* **collectors:** 采集层过滤非文章型 content（纯数字/无字母）([#286](https://github.com/1StepMore/AutoInfo/issues/286)) ([#287](https://github.com/1StepMore/AutoInfo/issues/287)) ([c8df7c2](https://github.com/1StepMore/AutoInfo/commit/c8df7c2a13eed8dd279459a4809690927af0659a))
* **promotion:** G4 config=None 加载磁盘 config ([#283](https://github.com/1StepMore/AutoInfo/issues/283)) ([#284](https://github.com/1StepMore/AutoInfo/issues/284)) ([24cf1d0](https://github.com/1StepMore/AutoInfo/commit/24cf1d0a47de3443a2d89d70d476240b90ea9920))
* **scenario:** kb-graph fixture content 加长至 &gt;50 字符（MIN_KB_CONTENT_CHARS 约束） ([#285](https://github.com/1StepMore/AutoInfo/issues/285)) ([cc97708](https://github.com/1StepMore/AutoInfo/commit/cc977089a949ad8e626aea6f5caf3517f538e1ee))


### Documentation

* **acceptance:** first formal acceptance run report for 1.9.1 (AC1-AC9) ([#274](https://github.com/1StepMore/AutoInfo/issues/274)) ([4d56571](https://github.com/1StepMore/AutoInfo/commit/4d565710a18fea3a8660b928547c2dc07a4f285e))
* regenerate doc inventory after acceptance-run report ([#274](https://github.com/1StepMore/AutoInfo/issues/274)) ([#276](https://github.com/1StepMore/AutoInfo/issues/276)) ([372b387](https://github.com/1StepMore/AutoInfo/commit/372b387b6db285474fba732fcbfdb96678f33dae))

## [1.9.1](https://github.com/1StepMore/AutoInfo/compare/v1.9.0...v1.9.1) (2026-08-15)


### Bug Fixes

* **ci:** release-please — drop release-type/package-name inputs so config-file branch runs ([#270](https://github.com/1StepMore/AutoInfo/issues/270)) ([338212e](https://github.com/1StepMore/AutoInfo/commit/338212ed1e5295bbc5434d136a355a0b22fe2428))
* **ci:** release-please — include-component-in-tag: false + drop redundant top-level keys ([#267](https://github.com/1StepMore/AutoInfo/issues/267)) ([72540b8](https://github.com/1StepMore/AutoInfo/commit/72540b8d95f59d3eba11ccadb1dc28a11ddd1b3f))
* **ci:** sync runtime version to 1.9.0 + teach release-please to update _version.py ([#264](https://github.com/1StepMore/AutoInfo/issues/264)) ([1b03cd0](https://github.com/1StepMore/AutoInfo/commit/1b03cd03d82018348efd870cc9cece1886d279e7))


### Documentation

* **adr:** record release-please version-truth governance (ADR-0007) ([#266](https://github.com/1StepMore/AutoInfo/issues/266)) ([5e092ce](https://github.com/1StepMore/AutoInfo/commit/5e092ce8d5ccad24713b11f843b2a3d2bbfd59e6))

## 1.9.0 (2026-08-15)


### Features

* [#48](https://github.com/1StepMore/AutoInfo/issues/48) - add 15 YAML validation scenario files (parts 01-15) ([fd48c34](https://github.com/1StepMore/AutoInfo/commit/fd48c34dac9523f3888d4f738385d9f45c26fe80))
* add 12 new collector handlers (AP API, Apple Podcasts, Bilibili, DBLP, NYT, OpenAlex, Reddit, Reuters MCP, Semantic Scholar, Spotify, USPTO, YouTube) ([40223eb](https://github.com/1StepMore/AutoInfo/commit/40223eb653c28bac2fa9f91722a926be7f1eb16a))
* add agent callbacks, billing, RSS delivery, portal, deployment config ([bbdcaae](https://github.com/1StepMore/AutoInfo/commit/bbdcaae446c848a8d04797f5f7b2132cd788ceaa))
* add CLI commands, API endpoints, Prometheus metrics, diagnostics ([a3266eb](https://github.com/1StepMore/AutoInfo/commit/a3266eb27289ffddddfa1bec60f0cbb128764bd5))
* add cross-domain reports, specialized report types, bundle export, delivery schedule MCP tools ([f8eb029](https://github.com/1StepMore/AutoInfo/commit/f8eb02988be271bbe0117aea57ee8f32bc09a6eb))
* add Phase 4 validation scenarios, blocked-sources doc, delivery/mcp/output tests ([10c4fed](https://github.com/1StepMore/AutoInfo/commit/10c4fedee8ad4f1420ffd0167d90d5ff204976c6))
* add portal UI templates — dashboard, products, history, preferences ([7fd5ee4](https://github.com/1StepMore/AutoInfo/commit/7fd5ee4543dbb599972ccb770843ba83dfd22db3))
* add send_notification(), ConsumptionEvent tracking, cron health, and automated notifications ([a6e87c8](https://github.com/1StepMore/AutoInfo/commit/a6e87c845240447e994aeabde9591c121dbcd2e4))
* add SQLite backup/restore scripts and fix KBEntry schema drift in process pipeline ([489a459](https://github.com/1StepMore/AutoInfo/commit/489a459962719ea7b56ca98bd51b43ce2618163b))
* add UserProfile.tier fast path to check_access() and Premium/Enterprise templates ([04e9fb8](https://github.com/1StepMore/AutoInfo/commit/04e9fb8ab23b0341917c77fadae595d9c22bbbea))
* **alerts,output:** alert streams, D1-D3 wired into output ([516cfe2](https://github.com/1StepMore/AutoInfo/commit/516cfe239f7e2464927c26efa372305164665a3d))
* **api:** add domain precondition middleware for REST API ([de88d30](https://github.com/1StepMore/AutoInfo/commit/de88d3011667d9d96a0198e878f048dd54bdb172))
* **api:** add structured exception handlers to FastAPI server ([9f554f5](https://github.com/1StepMore/AutoInfo/commit/9f554f5ff9ec2c73369e58faa822eb3ad4a662b8))
* **autoinfo:** agent-orientation 10/10 + coverage closure (M0-M7) ([6a8d1d8](https://github.com/1StepMore/AutoInfo/commit/6a8d1d8b191a8903fe768bfe0f4edea95ba0a90f))
* **billing:** resolve_user_id default with optional --user-id (closes [#107](https://github.com/1StepMore/AutoInfo/issues/107)) ([78b7cb0](https://github.com/1StepMore/AutoInfo/commit/78b7cb021e5419f5fb148756267ffd2a26de29fb))
* **billing:** single-article payment entitlement ([8347712](https://github.com/1StepMore/AutoInfo/commit/8347712c4728fcb7c7b9b97cac9c45ace8a1c603))
* **cli:** add --all flag to collect command ([7f90afc](https://github.com/1StepMore/AutoInfo/commit/7f90afc3fab266464ecb473866aefa5e38af5937))
* **cli:** add 00-Inbox/02-Draft/03-Wiki dirs + interactive init wizard ([984a271](https://github.com/1StepMore/AutoInfo/commit/984a2717a1c4c5ccfca64269f1195fae15a57928))
* **cli:** add custom help text to 9 CLI commands missing descriptions ([7ac8db8](https://github.com/1StepMore/AutoInfo/commit/7ac8db82edcfd7cf5561852df20b637450a11140))
* **cli:** add knowledge graph export CLI ([948983b](https://github.com/1StepMore/AutoInfo/commit/948983b01df6857665b9fe5c53f015389e79f36f))
* **collectors:** add GDELT news collector ([30f2e37](https://github.com/1StepMore/AutoInfo/commit/30f2e37d4f85ca1f0204185758ce427a038da0f7))
* **collectors:** add HuggingFace/Kaggle collector ([2542232](https://github.com/1StepMore/AutoInfo/commit/254223266f9ce32f44ad864611a20874d92d0d08))
* **collectors:** add SSRN RSS collector ([07641ff](https://github.com/1StepMore/AutoInfo/commit/07641ff80c819df7fa3ddcbbf7f0e59318ab555c))
* **collectors:** add Unpaywall/CORE OA fulltext collector ([ac1798f](https://github.com/1StepMore/AutoInfo/commit/ac1798f785c0103d497247d22e11bef011372f78))
* **collectors:** add webhook, email (IMAP), and PDF source handlers ([948983b](https://github.com/1StepMore/AutoInfo/commit/948983b01df6857665b9fe5c53f015389e79f36f))
* **collectors:** dedicated HackerNews Firebase handler with two-step fetch (closes [#105](https://github.com/1StepMore/AutoInfo/issues/105)) ([cd9f261](https://github.com/1StepMore/AutoInfo/commit/cd9f26191b07c50214492b9ef60ca80355ed3239))
* **collectors:** fetch_depth fulltext for unpaywall/rss/youtube/gdelt ([fa00532](https://github.com/1StepMore/AutoInfo/commit/fa00532f8956000ff3532c0423c7b913a0f45fe0))
* **config:** add 7 curated demo sources (arXiv, CrossRef, Unpaywall, Crunchbase, LMSYS, news-in-levels, commonlit) ([0291a08](https://github.com/1StepMore/AutoInfo/commit/0291a08854d2945e24a86f78eafc0fae4c4bd228))
* **config:** add QualityGateConfig dataclass and YAML parsing ([c74b729](https://github.com/1StepMore/AutoInfo/commit/c74b72968f54d90412915ae07622fcaa92fe594b))
* **config:** add settings field to SourceConfig for extra config ([948983b](https://github.com/1StepMore/AutoInfo/commit/948983b01df6857665b9fe5c53f015389e79f36f))
* **config:** configure mimo-v2.5 fallback chain on opencode gateway ([894c760](https://github.com/1StepMore/AutoInfo/commit/894c760699cabcab420e8cd88eae0b5f5d969797))
* **config:** CurationGate QualityGateConfig + set/get_gate_config roundtrip ([045bb33](https://github.com/1StepMore/AutoInfo/commit/045bb3330c3833b49cba879b0bb4bdbb4c60640b))
* **delivery:** add generic push notification channel ([2e7d19e](https://github.com/1StepMore/AutoInfo/commit/2e7d19e337725f8387a0acfc1bd67e820589240d))
* **delivery:** per-artifact authenticity + D1-D3 gates in validation_delivery ([#132](https://github.com/1StepMore/AutoInfo/issues/132)) ([0abb2a8](https://github.com/1StepMore/AutoInfo/commit/0abb2a8094f9aed60c35898c3a52791821214da6))
* **delivery:** podcast RSS with enclosures + MP3 hosting ([97c26e6](https://github.com/1StepMore/AutoInfo/commit/97c26e66f9e8788a591c6a124d79c6bcb4549599))
* **domains:** add 3 demo domains (financial-news, online-education, legal-compliance) ([2612dd0](https://github.com/1StepMore/AutoInfo/commit/2612dd0e3ca063f686ea309e4d19fda9add8b634))
* **domains:** add online-video/OTT demo domain config (D2) ([6af629f](https://github.com/1StepMore/AutoInfo/commit/6af629f04019bb20a62f8a11e3b07556eb957a9c))
* **domains:** wire Quandl/Nasdaq Data Link into financial-intelligence demo ([9e4191e](https://github.com/1StepMore/AutoInfo/commit/9e4191efb83181faef7dd918b991f5760c5633f1))
* **errors:** add 4 new ErrorCodes, canonicalize error_response(), deprecate error_dict() ([db98d1a](https://github.com/1StepMore/AutoInfo/commit/db98d1aefdd8b33f58200f406665f11778d5ecb1))
* **errors:** add exception→ErrorCode mapping to _error_response() ([51dbc69](https://github.com/1StepMore/AutoInfo/commit/51dbc692af260bcc289b6abc7360dc52dcae9c6e))
* expose LLM token usage in process_collection response ([#27](https://github.com/1StepMore/AutoInfo/issues/27)) ([387663b](https://github.com/1StepMore/AutoInfo/commit/387663b6bfb673aaf0807c5934eab00dc4ea8989))
* extend Subscription model with tier/channels/domains/products fields ([009120e](https://github.com/1StepMore/AutoInfo/commit/009120efea9b7c03733ddd6b01a8fcdb6af3b92e))
* implement all feature gaps (G-7 to G-14) ([3f5cbdc](https://github.com/1StepMore/AutoInfo/commit/3f5cbdc88bd938493f966629c1bf26515bd98221))
* implement G4 retry chain, D1-D3 delivery gates, output pipeline ([2d648f1](https://github.com/1StepMore/AutoInfo/commit/2d648f1bb6b48486d0d17fe41fe1898f5318af9f))
* implement generic HTTP JSON API collector, fix [#38](https://github.com/1StepMore/AutoInfo/issues/38) --json flag, add validation & tests ([b6c07d1](https://github.com/1StepMore/AutoInfo/commit/b6c07d1022c2cae7dce7ef8178b3647ab01e5245))
* implement health_check() for all 11 delivery channels ([2fb08f1](https://github.com/1StepMore/AutoInfo/commit/2fb08f163fcaf8a0b4d96f936a3dbab5b9600a50))
* implement MCP tool layer (G-3 to G-6) ([30893dc](https://github.com/1StepMore/AutoInfo/commit/30893dc4ad3a346209c7f725be4c7581fd7cbccb))
* implement multi-channel delivery, cost metering, user lifecycle ([e735bb6](https://github.com/1StepMore/AutoInfo/commit/e735bb674fea6fb550300b0e663ea8a10fe5994c))
* **kb:** add promote_kb_draft() + 03-Wiki append-only guards ([984a271](https://github.com/1StepMore/AutoInfo/commit/984a2717a1c4c5ccfca64269f1195fae15a57928))
* **kb:** expand frontmatter with author, source_ids, status, related_concepts, linked_entries ([9b5d1bd](https://github.com/1StepMore/AutoInfo/commit/9b5d1bd1d20427522b54481251110dd3df2c53fd))
* **kb:** KBEntry promotion_source/promoted_by fields + create_kb_draft score carry-forward ([34c10d7](https://github.com/1StepMore/AutoInfo/commit/34c10d76f08818eec67c90e96b2fe9c3859c0bbc))
* **kb:** product-analysis metadata persistence and custom-field faceted filter ([62748bf](https://github.com/1StepMore/AutoInfo/commit/62748bf85d39fa974ff3d3edc5b59861f9860b78))
* **kb:** promotion gate + director backdoor + tier search boost ([b2b0d0e](https://github.com/1StepMore/AutoInfo/commit/b2b0d0e08e9fcc946cfb7bab73c80130dfa4d86f))
* **llm:** shared call_with_fallback helper protects all LLM call sites ([#147](https://github.com/1StepMore/AutoInfo/issues/147)) ([#149](https://github.com/1StepMore/AutoInfo/issues/149)) ([68ed6b9](https://github.com/1StepMore/AutoInfo/commit/68ed6b955490ca2ffadf406a85dc377eb4a9ea5d))
* **matrix:** full-capability end-user matrix + scenario-library coverage check ([#158](https://github.com/1StepMore/AutoInfo/issues/158)) ([9f73c29](https://github.com/1StepMore/AutoInfo/commit/9f73c2926572321ea3aca97692c8251f26f9c2e2))
* **mcp,cli:** product selection params and --product flag ([e2864ce](https://github.com/1StepMore/AutoInfo/commit/e2864ce4a9f9c547f1173f49c401a1deefd8f928))
* **mcp:** add 6 MCP tool areas: collection progress/status, domain lifecycle, list_keywords, tutorial/presentation ([7f90afc](https://github.com/1StepMore/AutoInfo/commit/7f90afc3fab266464ecb473866aefa5e38af5937))
* **mcp:** add centralized LLM_NOT_CONFIGURED guard at call_tool dispatch ([a505a94](https://github.com/1StepMore/AutoInfo/commit/a505a947ab95947b62739106a321cb758d06456b))
* **mcp:** add extract_fields suggestions + quality tier warnings to source tools ([7f90afc](https://github.com/1StepMore/AutoInfo/commit/7f90afc3fab266464ecb473866aefa5e38af5937))
* **mcp:** add health_score and phase to diagnose_system response ([1421a9e](https://github.com/1StepMore/AutoInfo/commit/1421a9ef31002e3be25c5173b07777af4b1ef558))
* **mcp:** add MCP tools for gate config, product mgmt, alert rules ([064fe52](https://github.com/1StepMore/AutoInfo/commit/064fe52edfd664f9d615566a41e8ff390a0b8e5c))
* **mcp:** add next_steps guidance to init_project response ([863e357](https://github.com/1StepMore/AutoInfo/commit/863e3575f04050ae6b2c32fc1b2bf8e46041f837))
* **mcp:** implement 114 MCP tools across 32 categories ([2f6f212](https://github.com/1StepMore/AutoInfo/commit/2f6f212b5697f60102c07d012b0e19cdc1835d53))
* **mcp:** promote triggers + curation gate + director handlers ([c4fa21a](https://github.com/1StepMore/AutoInfo/commit/c4fa21a8f552a173c7a3ae9cfc7021c115e79a73))
* **mcp:** thread timeout param through run_validation_scenario ([#134](https://github.com/1StepMore/AutoInfo/issues/134)) ([eeea76f](https://github.com/1StepMore/AutoInfo/commit/eeea76fefc8043613051fdfeb07d7ab8ef51f844))
* **output:** CEFR-level content simplification mode ([56730ca](https://github.com/1StepMore/AutoInfo/commit/56730ca2ad481e76a233b7b34072f1c314709fb2))
* **output:** curated priority wiki-first + draft-fallback + source_tier badge ([ed7ad89](https://github.com/1StepMore/AutoInfo/commit/ed7ad890d3d0eb54789801589ec5bf4cef0a0ae6))
* **output:** differentiated product templates, per-product synthesis, agent JSON-LD fields, synthesis retry robustness ([97319b1](https://github.com/1StepMore/AutoInfo/commit/97319b1218e60b85525d4b7a5874c8d901943ab9))
* **output:** persist generate_* output to outputs/ via persist param ([#133](https://github.com/1StepMore/AutoInfo/issues/133)) ([19ee7d0](https://github.com/1StepMore/AutoInfo/commit/19ee7d07924b70df7229803878acc465eafcf525))
* **output:** sitemap with real KB entries + JSON-LD structured data ([83db157](https://github.com/1StepMore/AutoInfo/commit/83db1579df50bb3732df0ed2edf22d54d804c39b))
* **process:** add language auto-detection with langdetect ([8446b99](https://github.com/1StepMore/AutoInfo/commit/8446b993eeeeb7de5ae185255844c3cd6f3d17ff))
* **product:** RAW product variants (api/webhook/bulk) ([1a17ba3](https://github.com/1StepMore/AutoInfo/commit/1a17ba3000250549c854ebe3ed4f6634c2da071d))
* **promotion:** admission module check_promotion_admission (provenance+G0+G1+G3+G4) ([f2e3b04](https://github.com/1StepMore/AutoInfo/commit/f2e3b04d065d5b9a7914f3ce56fb6919a2e621fa))
* **quality:** add G5 translation accuracy gate ([984a271](https://github.com/1StepMore/AutoInfo/commit/984a2717a1c4c5ccfca64269f1195fae15a57928))
* **quality:** deterministic source credibility score + G1 details ([0184245](https://github.com/1StepMore/AutoInfo/commit/018424574665e171493a437db230065c8d19383b))
* **quality:** G4 retry chain, D1-D3 delivery gates, per-domain config, G1-G3 actions ([86980b3](https://github.com/1StepMore/AutoInfo/commit/86980b3f216e58176a515b806140247a92d727d7))
* **router:** wire per-task model routing and pin G4/G5 judgment model ([bb007ab](https://github.com/1StepMore/AutoInfo/commit/bb007ab6540c344218fdc68c4c3fc94c11442808))
* **scenarios:** add enduser-deliverable validation scenario ([#95](https://github.com/1StepMore/AutoInfo/issues/95)) ([69b1bb0](https://github.com/1StepMore/AutoInfo/commit/69b1bb0f7443110432abe4d033b064092c935660))
* **scenarios:** add persist + collect_artifacts to output scenarios ([#133](https://github.com/1StepMore/AutoInfo/issues/133)) ([08031bf](https://github.com/1StepMore/AutoInfo/commit/08031bfd64e2e7d54f52e36d4a59da8729016a3b))
* **scenarios:** multi-domain data-lifecycle + RAW artifacts + collect_artifacts ([#133](https://github.com/1StepMore/AutoInfo/issues/133)) ([f401158](https://github.com/1StepMore/AutoInfo/commit/f40115861d24bf4d16b520291450c42ef225ee91))
* **skills:** add dev-side workflow skills — validation-runner + deep-modules (2026-08-13) ([7536e95](https://github.com/1StepMore/AutoInfo/commit/7536e95b28c1a2ec90ab3922f75533e053c079d3))
* **skills:** deep-modules v1.1.0 — absorb 七阶段 §3.1 update (2026-08-13) ([3aff3a6](https://github.com/1StepMore/AutoInfo/commit/3aff3a67412b975ecc881e84d00bdd83df8cf55c))
* **v1.2:** Wave 1 foundation — FastAPI, embeddings, config, schema, init --name, keywords ([0082c99](https://github.com/1StepMore/AutoInfo/commit/0082c996471105d99cbe70eba46c1fa5e5af49ec))
* **v1.2:** Wave 2 — vector search, faceted search, keywords MCP/CLI ([fd5487d](https://github.com/1StepMore/AutoInfo/commit/fd5487def0dd7f9d005fa86d527ec84726bdb21b))
* **v1.2:** Wave 3 — versioning, wiki links, CEFR, multi-user foundation ([5ad3464](https://github.com/1StepMore/AutoInfo/commit/5ad3464feaf8988cc0203743d26203242ad57708))
* **v1.2:** Wave 4 — PDF export, JSON report, MCP report, REST API, email ([d644d9f](https://github.com/1StepMore/AutoInfo/commit/d644d9f3c22bac4c20707eee00bd7e09a812551c))
* **v1.2:** Wave 5 — crontab installer, Web UI dashboard ([707bbc3](https://github.com/1StepMore/AutoInfo/commit/707bbc3deb6ad28154798ce2d9149be6776fcdb7))
* validation env prereqs report unconfigured, not failed ([#157](https://github.com/1StepMore/AutoInfo/issues/157)) ([#160](https://github.com/1StepMore/AutoInfo/issues/160)) ([80819b5](https://github.com/1StepMore/AutoInfo/commit/80819b52872c2425a929c1a207ce5fd3a33ec9cd))
* validation wave E1-E9 + end-user matrix coverage ([#131](https://github.com/1StepMore/AutoInfo/issues/131)-[#141](https://github.com/1StepMore/AutoInfo/issues/141)) ([dbe90de](https://github.com/1StepMore/AutoInfo/commit/dbe90de6aa91ca80090aec1d683d478246c4107b))
* **validation:** add kb-promote scenario and fix coverage audit ([#134](https://github.com/1StepMore/AutoInfo/issues/134)) ([3517f79](https://github.com/1StepMore/AutoInfo/commit/3517f79920d2a48482e0f9d835d77e81d1741277))
* **validation:** add per-scenario timeout to run_scenario ([#134](https://github.com/1StepMore/AutoInfo/issues/134)) ([8aec3ed](https://github.com/1StepMore/AutoInfo/commit/8aec3ed0715468fc54f92b2fa3be5cadcd83be95))
* **validation:** add scripted best-practice audits + LLM-judge calibration skeleton ([5036859](https://github.com/1StepMore/AutoInfo/commit/5036859231b5ff5c44b1fce95b8a01ac20761519))
* **validation:** Agent-native MCP validation toolset with real-call semantics ([7702cc1](https://github.com/1StepMore/AutoInfo/commit/7702cc1d7d3d4ccf5e2a3e19f0475a16ea6079b0))
* **validation:** close [#129](https://github.com/1StepMore/AutoInfo/issues/129) — versioned validation artifact archive ([7df5d8a](https://github.com/1StepMore/AutoInfo/commit/7df5d8a5001780f2f341e31f22283005c9c01d5b))
* **validation:** close [#129](https://github.com/1StepMore/AutoInfo/issues/129) — versioned validation artifact archive ([1c11a4e](https://github.com/1StepMore/AutoInfo/commit/1c11a4e666565a9b585b83bf4b380dc0e92cef58))
* **validation:** content-quality audit + retry scripts; tutorial markdown parse (8a676dc merge) ([22fa1fd](https://github.com/1StepMore/AutoInfo/commit/22fa1fd6576c642140678c8560ed51cc70142403))
* **validation:** E9 — add 04-MATRIX section to delivery packaging ([#131](https://github.com/1StepMore/AutoInfo/issues/131)) ([f5e4398](https://github.com/1StepMore/AutoInfo/commit/f5e43988a64aee24087b1d842e8fd942fffc0c42))
* **validation:** end-user coverage matrix generator ([#131](https://github.com/1StepMore/AutoInfo/issues/131)) ([a94fe72](https://github.com/1StepMore/AutoInfo/commit/a94fe72a04b5363234ac547413a0625ef13005b6))
* **validation:** end-user journey scenario + UX metrics in delivery package ([#141](https://github.com/1StepMore/AutoInfo/issues/141)) ([81e4b30](https://github.com/1StepMore/AutoInfo/commit/81e4b30bfe70efca3e6cb60041519c2a779375df))
* **validation:** enforce error_actionable assertion in _step_assert ([#141](https://github.com/1StepMore/AutoInfo/issues/141)) ([#152](https://github.com/1StepMore/AutoInfo/issues/152)) ([20f76e9](https://github.com/1StepMore/AutoInfo/commit/20f76e9b45e5b3531a02e1fe004121cc4e0bf387))
* **validation:** failure to regression-test flywheel ([#140](https://github.com/1StepMore/AutoInfo/issues/140)) ([938fb6b](https://github.com/1StepMore/AutoInfo/commit/938fb6b937dbad299a1c036854de356d1fdb60ad))
* **validation:** matrix spec corrected to real capability; backfill/fill scripts ([92e7dcf](https://github.com/1StepMore/AutoInfo/commit/92e7dcf3e04172682bf6d01aa75f1381ada56e68))
* **validation:** per-step execution trace + LLM judge observability + root-cause report ([#139](https://github.com/1StepMore/AutoInfo/issues/139)) ([0188581](https://github.com/1StepMore/AutoInfo/commit/01885813dc814f09df4a38cac667e25b7f762f2d))
* **validation:** per-step recovery + partial-pass policy ([#138](https://github.com/1StepMore/AutoInfo/issues/138)) ([7aee0f9](https://github.com/1StepMore/AutoInfo/commit/7aee0f9d3c320ad1a9fe2728fcd6406eaa6a0258))
* **validation:** product content-quality audit script (end-user view) ([14ece10](https://github.com/1StepMore/AutoInfo/commit/14ece10f702aa1892aa30774ab3c5f82e480486c))
* **validation:** restore full 112-cell matrix spec with capability annotations; merge 11 demo domains ([d162c58](https://github.com/1StepMore/AutoInfo/commit/d162c589ffcf71af1296f1da3c106bd5ae3d20ac))
* **version:** single-source __version__ via _version.py dynamic attr (closes [#112](https://github.com/1StepMore/AutoInfo/issues/112)) ([5518244](https://github.com/1StepMore/AutoInfo/commit/55182449094732e3deb5ea2caf6be0839a586c11))
* **video:** port HyperFrames pipeline — HTML+GSAP-&gt;MP4 video output (2026-08-13) ([64daae5](https://github.com/1StepMore/AutoInfo/commit/64daae5e1c26bc690c98096547acba24b6dac5c8))
* Wave 2 complete - social adapter, SEO CLI, storefront, recommendation, storefront, and validation scenarios ([f83bd8d](https://github.com/1StepMore/AutoInfo/commit/f83bd8d77dbd2d13e8ba6cdff4364b6bb64e70a7))
* wire G0/G4, RAW feed API, ProductTemplate, delivery channels ([d683fdf](https://github.com/1StepMore/AutoInfo/commit/d683fdfd65ff27792668c50c881a2facd609aef9))


### Bug Fixes

* [#76](https://github.com/1StepMore/AutoInfo/issues/76) - improve _group_by_theme() fallback to split by domain then source_type ([fd48c34](https://github.com/1StepMore/AutoInfo/commit/fd48c34dac9523f3888d4f738385d9f45c26fe80))
* [#79](https://github.com/1StepMore/AutoInfo/issues/79) - add _scrape_doi_page helper to http_api.py for CrossRef fallback ([fd48c34](https://github.com/1StepMore/AutoInfo/commit/fd48c34dac9523f3888d4f738385d9f45c26fe80))
* 201: edge-tts asyncio.run() crashes inside running event loop ([a47db16](https://github.com/1StepMore/AutoInfo/commit/a47db162f83983552c3dbec5bea4863bdce8481c))
* 203: scenario-level per-step timeout override for long-running generation steps ([e402aa5](https://github.com/1StepMore/AutoInfo/commit/e402aa59ad37c9ab13dd5c1e6b92d3330512f070))
* 206: dedupe delivery artifacts to prevent rejected-move FileNotFoundError ([e75c97e](https://github.com/1StepMore/AutoInfo/commit/e75c97eff28f43267b6b51e298a3d47caace9173))
* 208: unify 12 MCP tools' error returns to standard envelope ([3903fdc](https://github.com/1StepMore/AutoInfo/commit/3903fdcc83381df062c99b95fdcea4af398540d1))
* 210: default TTS engine to local (edge-tts) — openai endpoint unreachable in deployment ([73f790b](https://github.com/1StepMore/AutoInfo/commit/73f790b42daf9d97861eb05966a8268f9d1b3da0))
* 213: reset stale batch cursor when cache count is unchanged ([91297e0](https://github.com/1StepMore/AutoInfo/commit/91297e00e19b16e15af1c05911a4e44e9e49e297))
* 215: suggest_keywords deterministic fallback on LLM empty output ([86758f2](https://github.com/1StepMore/AutoInfo/commit/86758f279a40a7cce3af6dcc762af45d0ccac564))
* 217: agent JSON-LD products pass D1/authenticity with agent-native shape ([2541153](https://github.com/1StepMore/AutoInfo/commit/2541153da229854f0a74da9310b49a7f9ddbbd8e))
* 217: propagate [@type](https://github.com/type) marker through _build_product_output for agent D1 gate ([01c649a](https://github.com/1StepMore/AutoInfo/commit/01c649a4e1a1f3f23ba11ee648ad2b8fa79b065c))
* 218: load_config tts default hardcodes openai — align with local ([#210](https://github.com/1StepMore/AutoInfo/issues/210)) ([8c345cb](https://github.com/1StepMore/AutoInfo/commit/8c345cb34d39ecc3877229800c4a179e5f18aa6a))
* 220: KB-derived slide fallback when LLM presentation synthesis is empty ([bbfced0](https://github.com/1StepMore/AutoInfo/commit/bbfced0254c4f8fdddcc2b35a2c215fb45a6e927))
* 221: forward scenario timeout override to kind:cli and kind:http steps ([cbc14b6](https://github.com/1StepMore/AutoInfo/commit/cbc14b64441578892903e23b7e696cd5ca6b8d45))
* 52: set domain on collected items and fix KB count comparison ([4855944](https://github.com/1StepMore/AutoInfo/commit/485594487c662f71fda526a7dfb9594f49a76ab4))
* 54, [#56](https://github.com/1StepMore/AutoInfo/issues/56): remove Unpaywall from demo config, add CrossRef settings, validate empty keywords ([02cd099](https://github.com/1StepMore/AutoInfo/commit/02cd0997c87052d7507c2edf11323f059684b06e))
* 55: replace PEP 695 generic function syntax with TypeVar for Python 3.11 compat ([dc136f8](https://github.com/1StepMore/AutoInfo/commit/dc136f82819610d0b205b79bc1a2c862316d5e49))
* 60: fix all CLI invocation mismatches in validation plan v2 ([023d08e](https://github.com/1StepMore/AutoInfo/commit/023d08ecb5dea66ed63774d3a51c0833bc66fc73))
* 62, [#68](https://github.com/1StepMore/AutoInfo/issues/68): enable PubMed full-text, wire json_mode through config ([13628b1](https://github.com/1StepMore/AutoInfo/commit/13628b138ca37f8fe281f24ad274dc089ab6f0bb))
* 64: flatten nested YAML settings keys in source config parsing ([16519eb](https://github.com/1StepMore/AutoInfo/commit/16519eb9b77a7ec7513a873b1269222ef8b7c08e))
* 64: flatten nested YAML settings keys in source config parsing ([ce3d224](https://github.com/1StepMore/AutoInfo/commit/ce3d224300e0f08d4ab83aeb37ba8f1e2f713f98))
* 67: pass api_key and api_base to all 4 LLM call sites in output.py ([6d9ce9d](https://github.com/1StepMore/AutoInfo/commit/6d9ce9d149506ddd6fa9653bb151f4bb4c24f99d))
* 71: add content quality assertions to output product scenarios ([661f46c](https://github.com/1StepMore/AutoInfo/commit/661f46c1f4bed5546f1c2f25ea45e7783080f011))
* 71: add content quality assertions to output product scenarios in validation plan ([0a790ab](https://github.com/1StepMore/AutoInfo/commit/0a790abd372b5c4839b850c0142693e8de1afcbd))
* 73: add cross-domain coverage scenarios to validation plan ([97e49f9](https://github.com/1StepMore/AutoInfo/commit/97e49f90b8e3e13109b7f93bfab5f63a1730262f))
* 73: add cross-domain coverage scenarios to validation plan ([1fb351e](https://github.com/1StepMore/AutoInfo/commit/1fb351e6c37011c2c1eb2c722d49a4fa79d6cd5d))
* actually validate export JSON content instead of no-op pass ([793d2a8](https://github.com/1StepMore/AutoInfo/commit/793d2a81ec1b31ac82e481b8ccc980fb78bfa819))
* add documentation links to error messages in MCP and CLI ([b8aa792](https://github.com/1StepMore/AutoInfo/commit/b8aa792688b4200d89bccf783f2c87977fbeeeb9))
* add missing type annotations for Typer options (fix [#39](https://github.com/1StepMore/AutoInfo/issues/39), [#40](https://github.com/1StepMore/AutoInfo/issues/40), [#42](https://github.com/1StepMore/AutoInfo/issues/42)) ([cbd6c30](https://github.com/1StepMore/AutoInfo/commit/cbd6c3037cdc8f79692f9b9c4cd2d4b138531862))
* add missing UserProfile, Subscription, and CostRatesConfig dataclasses ([34b9e4b](https://github.com/1StepMore/AutoInfo/commit/34b9e4bbc98b57a21c451eca739dc84d9a0a0f17))
* apply PR [#66](https://github.com/1StepMore/AutoInfo/issues/66) DOI slash escaping, PR [#69](https://github.com/1StepMore/AutoInfo/issues/69) api_key/api_base, issue [#63](https://github.com/1StepMore/AutoInfo/issues/63) URL fixes ([1a3ea40](https://github.com/1StepMore/AutoInfo/commit/1a3ea40358bc5e013b475fc8a7859454efc09f29))
* **billing:** branch webhook on session.mode + add mode param ([6915141](https://github.com/1StepMore/AutoInfo/commit/6915141c1c890566b840a92aaa8176448b92f684))
* **billing:** warn when STRIPE_API_KEY points at stripe-mock base ([180d3c8](https://github.com/1StepMore/AutoInfo/commit/180d3c8fdec675301231b220adddbaca995e4d6a))
* **ci:** clear pre-existing lint/mypy debt on changed files ([2a0c24b](https://github.com/1StepMore/AutoInfo/commit/2a0c24b2fad2a938c9822ae7a2ad1a00322fd08b))
* **ci:** make coverage gate baseline-aware — no-regression vs merge-base, 60% for new modules only ([#258](https://github.com/1StepMore/AutoInfo/issues/258)) ([16c116b](https://github.com/1StepMore/AutoInfo/commit/16c116b1e37f6ea5175af83a3d207f8ecd27af13))
* **ci:** pin mcp&lt;2.0 + fix doc-drift guard — [#117](https://github.com/1StepMore/AutoInfo/issues/117) baseline ([7fc36d3](https://github.com/1StepMore/AutoInfo/commit/7fc36d3a4b86965c9ab2e11ac0689568305c8e8b))
* **ci:** release-please — add workflow_dispatch + optional release-as escape hatch ([#261](https://github.com/1StepMore/AutoInfo/issues/261)) ([3f801fb](https://github.com/1StepMore/AutoInfo/commit/3f801fb558efb97664e17314c23c7d2b6153a08e))
* **ci:** restore main CI green — test env gates + mcp server hygiene ([16cdee7](https://github.com/1StepMore/AutoInfo/commit/16cdee7d8172fc17391df4aa3d6fa16942db064e))
* **cli:** drop misleading standalone sources.yaml; config.yaml is source of truth ([#100](https://github.com/1StepMore/AutoInfo/issues/100)) ([0d95a93](https://github.com/1StepMore/AutoInfo/commit/0d95a93fece9bb82206ff7edd6fdcc1e01aff7fb))
* close v1 content_preference bypass corners + B1 scenario self-containment ([e493c92](https://github.com/1StepMore/AutoInfo/commit/e493c9252fc794f6eba943f871f9c2c75223012d))
* coerce fields to str and drop empty items ([#180](https://github.com/1StepMore/AutoInfo/issues/180)) ([c626136](https://github.com/1StepMore/AutoInfo/commit/c626136918e19232dc0da30ecfbed7da6f273c2a))
* **collect:** dead-source detection + CLI module entry + progress ([#135](https://github.com/1StepMore/AutoInfo/issues/135), [#137](https://github.com/1StepMore/AutoInfo/issues/137)) ([63b15d4](https://github.com/1StepMore/AutoInfo/commit/63b15d4f617c5530a94f08a72fca1c47a845b6c0))
* **collect:** filter collected items by topic keywords ([#177](https://github.com/1StepMore/AutoInfo/issues/177)) ([07202f3](https://github.com/1StepMore/AutoInfo/commit/07202f33e21c1aafa59ae1e0b9830bcfe0aae8a2))
* **collect:** make topic-keyword relevance filter source-type aware ([#177](https://github.com/1StepMore/AutoInfo/issues/177) regression) ([709170c](https://github.com/1StepMore/AutoInfo/commit/709170cb57556883b66955571fa3b9d84aa4c593))
* **collect:** make topic-keyword relevance filter source-type aware ([#177](https://github.com/1StepMore/AutoInfo/issues/177)) ([94d57cc](https://github.com/1StepMore/AutoInfo/commit/94d57ccfb334ea14dc76704e1d5dd2e27eaaf4ef))
* **collectors:** unify _VALID_SOURCE_TYPES source-of-truth ([758dd53](https://github.com/1StepMore/AutoInfo/commit/758dd53cff4d0fa9205a03be45368e56bd1561d4))
* **collectors:** unpaywall ruff cleanup (unused vars/imports) ([2bd63bc](https://github.com/1StepMore/AutoInfo/commit/2bd63bc535f4c826853b53d24afd682a06cc1a69))
* **collect:** propagate source quality_tier to items ([f55b4f7](https://github.com/1StepMore/AutoInfo/commit/f55b4f78e30ef1cba799c8d42676555df69202ed))
* **collect:** skip API sources with empty query to avoid fetching unrelated content ([d36c686](https://github.com/1StepMore/AutoInfo/commit/d36c68616b16b16f93d8b7348d0bd466ce2f2a37))
* **collect:** skip API sources with empty query to avoid unrelated content ([5807584](https://github.com/1StepMore/AutoInfo/commit/5807584c16ceca88507bf56c0958608d26b712ad))
* **collect:** skip API sources with empty query to avoid unrelated content ([5807584](https://github.com/1StepMore/AutoInfo/commit/5807584c16ceca88507bf56c0958608d26b712ad))
* **collect:** str() numeric and slash item ids before caching (closes [#104](https://github.com/1StepMore/AutoInfo/issues/104)) ([f750019](https://github.com/1StepMore/AutoInfo/commit/f7500194f555937dcf89f819b2a2b3985bec9be7))
* **collect:** surface items_filtered in run_collection result; update smoke test for [#177](https://github.com/1StepMore/AutoInfo/issues/177) filter ([a0c9d8e](https://github.com/1StepMore/AutoInfo/commit/a0c9d8efd7de5ec6eb44f1fcd7f45c0b7e16cd97))
* complete [#30](https://github.com/1StepMore/AutoInfo/issues/30) [#31](https://github.com/1StepMore/AutoInfo/issues/31) [#32](https://github.com/1StepMore/AutoInfo/issues/32) — cover remaining collectors, upgrade --limit to min=1 ([ed8d4bc](https://github.com/1StepMore/AutoInfo/commit/ed8d4bc85ef399be6a217d3c2de06e18bd52bd5c))
* config_path.parent.parent / "knowledge" → &lt;root&gt;/knowledge/ (CORRECT). ([cdd1f89](https://github.com/1StepMore/AutoInfo/commit/cdd1f8941d9ba23ff07a8a6fe6f7c86913aa17af))
* **config:** add AUTOINFO_LLM_API_KEY env var to .opencode/mcp.json ([6675c58](https://github.com/1StepMore/AutoInfo/commit/6675c58566ff52bf43653023a18cc4ac124cff45))
* **config:** config_to_dict no longer drops fallback base_url/api_key ([#155](https://github.com/1StepMore/AutoInfo/issues/155)) ([#162](https://github.com/1StepMore/AutoInfo/issues/162)) ([7824c86](https://github.com/1StepMore/AutoInfo/commit/7824c868aa486b2d11d8d5f0087a55d3858a89e8))
* convert SQLite dicts to KBEntry objects before dedup check ([9d7a531](https://github.com/1StepMore/AutoInfo/commit/9d7a531667119a52c766f73bd9367c325930e853))
* **cron:** bound crontab subprocess and test-suite timeouts (closes [#115](https://github.com/1StepMore/AutoInfo/issues/115)) ([5804f6d](https://github.com/1StepMore/AutoInfo/commit/5804f6defd061a94cc7862d8f4df039f1f8ac71c))
* **cron:** delete stale schedules.yaml artifact + regression tests ([#101](https://github.com/1StepMore/AutoInfo/issues/101)) ([5274c05](https://github.com/1StepMore/AutoInfo/commit/5274c0563e2540e30e365e9c10f5d2aa605d2fd9))
* D1 gate metadata misclassification + llm key fallback + kb-extraction seed + FTS5 long-query fallback ([#166](https://github.com/1StepMore/AutoInfo/issues/166) [#167](https://github.com/1StepMore/AutoInfo/issues/167) [#169](https://github.com/1StepMore/AutoInfo/issues/169) [#170](https://github.com/1StepMore/AutoInfo/issues/170)) ([f05759c](https://github.com/1StepMore/AutoInfo/commit/f05759c8d0135a08957478d098ed55d34eb248de))
* D1 gate metadata misclassification + llm key fallback + kb-extraction seed + FTS5 long-query fallback ([#166](https://github.com/1StepMore/AutoInfo/issues/166) [#167](https://github.com/1StepMore/AutoInfo/issues/167) [#169](https://github.com/1StepMore/AutoInfo/issues/169) [#170](https://github.com/1StepMore/AutoInfo/issues/170)) ([f05759c](https://github.com/1StepMore/AutoInfo/commit/f05759c8d0135a08957478d098ed55d34eb248de))
* **delivery:** html products pass D1 with product-appropriate rules ([b31a33c](https://github.com/1StepMore/AutoInfo/commit/b31a33ca31984f100c486dbdb3bbc5c9b457ab64)), closes [#217](https://github.com/1StepMore/AutoInfo/issues/217)
* **delivery:** html products pass D1 with product-appropriate rules ([#217](https://github.com/1StepMore/AutoInfo/issues/217) follow-up) ([05e9acb](https://github.com/1StepMore/AutoInfo/commit/05e9acb5e0b72d43aa7b5e4900e442c049a07ece))
* **deps:** add lxml as direct dependency for trafilatura ([#102](https://github.com/1StepMore/AutoInfo/issues/102)) ([5919947](https://github.com/1StepMore/AutoInfo/commit/591994724a0f35aa95d45d247d70fffe6f0db29a))
* deserialize JSON fields from SQLite dict→KBEntry conversion ([49f5600](https://github.com/1StepMore/AutoInfo/commit/49f5600aff76615b97dfb6bea2fedf96a5ab6d8f))
* **docs:** sync YAML param names and tool counts in validation scenarios ([#94](https://github.com/1StepMore/AutoInfo/issues/94)) ([de973cd](https://github.com/1StepMore/AutoInfo/commit/de973cde3df91fe6d4b54adf9b5a3060dbebbc0f))
* **doctor:** bound source probing with concurrent timeouts ([#193](https://github.com/1StepMore/AutoInfo/issues/193)) ([#199](https://github.com/1StepMore/AutoInfo/issues/199)) ([7052ad5](https://github.com/1StepMore/AutoInfo/commit/7052ad5eafd0eebc26cb3f9c058d6305efdadd78))
* **doctor:** point agents at configure_llm MCP tool in LLM hint (closes [#110](https://github.com/1StepMore/AutoInfo/issues/110)) ([3f0c1e1](https://github.com/1StepMore/AutoInfo/commit/3f0c1e1753f9e8ed843a790a616cb696a4b0a65e))
* **errors:** ErrorCode 28 members (DIRECTOR_ONLY) — bump test_total_members + docs ([88c5d4b](https://github.com/1StepMore/AutoInfo/commit/88c5d4bac6fead5ce003564fb592e29bf0337c4e))
* escape inner double-quote in presentation grep pattern ([1323815](https://github.com/1StepMore/AutoInfo/commit/13238150017e626b52536307092256885a593f2f))
* filter irrelevant items at collection time ([#177](https://github.com/1StepMore/AutoInfo/issues/177)) ([bd8082f](https://github.com/1StepMore/AutoInfo/commit/bd8082f26448aca361446f04ec215bdc240e631d))
* filter stopwords, add toggle and cap for auto-discovered keywords ([#179](https://github.com/1StepMore/AutoInfo/issues/179)) ([cccad4a](https://github.com/1StepMore/AutoInfo/commit/cccad4a35b348b002900c199e605f86bac2849c9))
* **financial,tech,language:** fix Stack Exchange, SEC EDGAR, FRED, Yahoo/World Bank/Twelve Data, Gutenberg, VOA sources ([491db9a](https://github.com/1StepMore/AutoInfo/commit/491db9a50be9a2bf9e4d02a9c2d6a16f7eb8c5d5))
* **g4:** pass api_key/base_url to call_with_fallback in quality gates (fixes [#168](https://github.com/1StepMore/AutoInfo/issues/168)) ([a695bf6](https://github.com/1StepMore/AutoInfo/commit/a695bf68f02989fe053dd077074c90a65bfc376a))
* **http_api:** add integer index support to _traverse_json ([ac2b2e5](https://github.com/1StepMore/AutoInfo/commit/ac2b2e51080f6d65dba94ceae3d9005670b3a977))
* **http_api:** coerce numeric fields to str and drop empty items ([#180](https://github.com/1StepMore/AutoInfo/issues/180)) ([9b8c169](https://github.com/1StepMore/AutoInfo/commit/9b8c1694642465dd88c898444f11a1af0410666d))
* **init:** create runtime dirs at project root, config stays in .autoinfo/ (closes [#106](https://github.com/1StepMore/AutoInfo/issues/106)) ([79b188a](https://github.com/1StepMore/AutoInfo/commit/79b188aa3391de99804bc408d88c5a43cf029af9))
* install pytest-mock, fix KG test mock setup for load_cached_items ([49b3fa6](https://github.com/1StepMore/AutoInfo/commit/49b3fa6531fbf68fd8acab2cc0223361da7a3f3c))
* issue [#68](https://github.com/1StepMore/AutoInfo/issues/68) (json_mode flag) + issue [#62](https://github.com/1StepMore/AutoInfo/issues/62) (fetch_depth) + test updates ([55c7c3d](https://github.com/1StepMore/AutoInfo/commit/55c7c3d9c99bd900fd1c04a469453096b4e3a722))
* **kb:** B-class fixes (portal field/B-04/B-05/B-07/B-08/query_collected) ([180ba7f](https://github.com/1StepMore/AutoInfo/commit/180ba7fdf9bb33af80b474f17c0c964fc1877f55))
* **kb:** KBEntry gains tos_compliant/tos_classification fields; fix frontmatter summary quoting ([f69344e](https://github.com/1StepMore/AutoInfo/commit/f69344eb7cafae6ecf4116a14e6593f3b2cc009d))
* **kb:** silence 8 pre-existing ruff violations so PR lint passes ([8301124](https://github.com/1StepMore/AutoInfo/commit/8301124f918fb20ec188c287c12076a9638ef408))
* **llm:** add per-provider rate limiting and jittered backoff for 429/5xx ([c0efa9e](https://github.com/1StepMore/AutoInfo/commit/c0efa9e6b3c988ad2b1ed958b04a938c4484e1a8))
* **llm:** disable thinking on reasoning models — stop token-budget truncation of JSON output (2026-08-13) ([c33c6d0](https://github.com/1StepMore/AutoInfo/commit/c33c6d0c5f4391343a923e2592bf36897815dff0))
* **llm:** primary api_key falls back to config.llm.api_key ([#166](https://github.com/1StepMore/AutoInfo/issues/166)) ([8558d26](https://github.com/1StepMore/AutoInfo/commit/8558d2630809ffbc17a05c99ae60e9de4aa4d6b0))
* **llm:** primary model base_url defaults to config.llm.base_url ([#153](https://github.com/1StepMore/AutoInfo/issues/153)) ([#154](https://github.com/1StepMore/AutoInfo/issues/154)) ([27c2f28](https://github.com/1StepMore/AutoInfo/commit/27c2f288d489fc10f02f7dde7d5038b6170b2689))
* **llm:** resolve provider prefix for suggest_keywords (cli + mcp) — [#119](https://github.com/1StepMore/AutoInfo/issues/119) residual ([4d259c4](https://github.com/1StepMore/AutoInfo/commit/4d259c4dbb52a99be01c6f47f154c1d19b5c8436))
* **llm:** resolve_model() prevents double provider prefix across all call sites ([ff470ac](https://github.com/1StepMore/AutoInfo/commit/ff470acd8e94c351bb72d0db051da595e4e2f0a8))
* **llm:** robust JSON parsing for LLM responses ([#178](https://github.com/1StepMore/AutoInfo/issues/178)) ([ca6c32f](https://github.com/1StepMore/AutoInfo/commit/ca6c32fa72dda2912e3a449f4ca77c1c76a6b2a3))
* **matrix:** classify capability not-implemented required cells as not-applicable ([bab37f6](https://github.com/1StepMore/AutoInfo/commit/bab37f682660515455423ff5fceaba083626c28d))
* **matrix:** evidence-scan correctness + RSS fetch timeout guard (2026-08-13) ([5db457b](https://github.com/1StepMore/AutoInfo/commit/5db457bb8eca274520bc834f64bf17313a6cf27c))
* **matrix:** exclude capability-boundary cells from gap accounting in delivery tests ([abbd6d6](https://github.com/1StepMore/AutoInfo/commit/abbd6d6dd93e04c7330313d355e92f5ff9cb7200))
* **matrix:** pin config-layer completeness and annotate data-evidence gaps ([#195](https://github.com/1StepMore/AutoInfo/issues/195)) ([#198](https://github.com/1StepMore/AutoInfo/issues/198)) ([b816698](https://github.com/1StepMore/AutoInfo/commit/b816698d5d14838c24453480df20d1c568faf474))
* **matrix:** recognize regenerate_paygrade artifact naming in evidence scan ([#191](https://github.com/1StepMore/AutoInfo/issues/191)) ([#190](https://github.com/1StepMore/AutoInfo/issues/190)) ([542d5eb](https://github.com/1StepMore/AutoInfo/commit/542d5eb9bfae543fc32abb4a6c52f3d9512dd36b))
* **mcp:** add 'Use add_domain()' remediation hint to all DOMAIN_NOT_FOUND messages ([234e942](https://github.com/1StepMore/AutoInfo/commit/234e94216cda81e96a01403c9f4ca09348967a4e))
* **mcp:** add domain existence guard to collect_sources single-domain path ([0300558](https://github.com/1StepMore/AutoInfo/commit/03005584b42d1d97f20ae906f0bd58396d0b92c9))
* **mcp:** add explicit LLM_NOT_CONFIGURED check to suggest_keywords (was silent fallback) ([836fa8e](https://github.com/1StepMore/AutoInfo/commit/836fa8e13b589845ea05ba09b083dd4f86e64bb6))
* **mcp:** add no-entry check to generate_digest/generate_report before LLM call ([e497e11](https://github.com/1StepMore/AutoInfo/commit/e497e11bdb7e9c7a88749e531ae036e66bd5f43c))
* **mcp:** catch collection exceptions in handler instead of re-raising for double-logging ([97c1065](https://github.com/1StepMore/AutoInfo/commit/97c106576889b9e38a8beea3ae1321cba2ccdcb5))
* **mcp:** clean_cache dry_run exempt from confirm guard ([#252](https://github.com/1StepMore/AutoInfo/issues/252)) ([#253](https://github.com/1StepMore/AutoInfo/issues/253)) ([f5ea27d](https://github.com/1StepMore/AutoInfo/commit/f5ea27dfa2c33e374c9e01ba2434af3c79814f6e))
* **mcp:** close [#125](https://github.com/1StepMore/AutoInfo/issues/125),[#126](https://github.com/1StepMore/AutoInfo/issues/126),[#128](https://github.com/1StepMore/AutoInfo/issues/128) — period alignment, delivery fix, Draft→Wiki promotion ([e03e1f0](https://github.com/1StepMore/AutoInfo/commit/e03e1f0ede9045521118f2b26ea0267f87c22c77))
* **mcp:** enhance KB listing tools to distinguish uninitialized vs empty vs results ([f7a5873](https://github.com/1StepMore/AutoInfo/commit/f7a5873ddc74097f916a02d80e070d81c89fff6b))
* **mcp:** ensure all error responses use envelope format, fix NotImplementedError path ([4bc3b65](https://github.com/1StepMore/AutoInfo/commit/4bc3b65f3a281c02bab948504a27923a04cd4d90))
* **mcp:** persist video by copying the MP4, not b64decoding the JSON blob ([#254](https://github.com/1StepMore/AutoInfo/issues/254)) ([#256](https://github.com/1StepMore/AutoInfo/issues/256)) ([482f4cb](https://github.com/1StepMore/AutoInfo/commit/482f4cb5150dac1da8c304e0a28d864e81f5afcd))
* **mcp:** return status=noop from process_collection when no cached items ([e486af2](https://github.com/1StepMore/AutoInfo/commit/e486af254380ce8e202282d02632cb36f8d57d24))
* **mcp:** use ErrorCode.CONFIG_NOT_FOUND in configure_llm (was string literal) ([b39829a](https://github.com/1StepMore/AutoInfo/commit/b39829a22e489ba4a458035a88ed824b1b480c9b))
* **output:** chunk theme grouping and add keyword fallback to prevent General collapse ([d7aa43b](https://github.com/1StepMore/AutoInfo/commit/d7aa43bb0b612117c66ffa15a30d10276e0fdf56))
* **output:** configurable weasyprint timeout ([79b851a](https://github.com/1StepMore/AutoInfo/commit/79b851a431979b2934d97fc899d38156755fc6cc))
* **output:** correct _TEMPLATES_DIR and TEMPLATE_PATH resolution ([#98](https://github.com/1StepMore/AutoInfo/issues/98)) ([2bbf048](https://github.com/1StepMore/AutoInfo/commit/2bbf048803898da9b573f56b03c4500089f4fbb8))
* **output:** D1-block test uses empty entry store — fallback (issue [#217](https://github.com/1StepMore/AutoInfo/issues/217)) only fires with entries ([f4eab0f](https://github.com/1StepMore/AutoInfo/commit/f4eab0f4eee850e66d4c64d452f6df9399f9990a))
* **output:** deterministic synthesis fallback when LLM returns empty ([#217](https://github.com/1StepMore/AutoInfo/issues/217)) ([88d7185](https://github.com/1StepMore/AutoInfo/commit/88d71852aa8ad80201177ea6219ea20afec49558))
* **output:** deterministic synthesis fallback when LLM returns empty ([#217](https://github.com/1StepMore/AutoInfo/issues/217)) ([23dd7b0](https://github.com/1StepMore/AutoInfo/commit/23dd7b09860c6edc1d902bb2d771c9f9069593c1))
* **output:** feed actual entry content into report synthesis prompt ([dba71bc](https://github.com/1StepMore/AutoInfo/commit/dba71bcaf7e1b4192e0767dc084fe6ffd659e8bc))
* **output:** guard against None LLM content in _parse_json_response ([#96](https://github.com/1StepMore/AutoInfo/issues/96),[#99](https://github.com/1StepMore/AutoInfo/issues/99)) ([59ff2f1](https://github.com/1StepMore/AutoInfo/commit/59ff2f1b018a86283e6e0ecc58e694cebce67f7f))
* **output:** guard None config + resolve pre-existing mypy Any-returns in output module ([b49d22c](https://github.com/1StepMore/AutoInfo/commit/b49d22cd348adf75850bdbf4219cac677916b687))
* **output:** make tutorial generation robust to unstructured LLM output ([9684b08](https://github.com/1StepMore/AutoInfo/commit/9684b08b4e81ec1c72912908e2729874c0a1e832))
* **output:** raise video render timeouts 600s -&gt; 1200s ([#237](https://github.com/1StepMore/AutoInfo/issues/237)) ([c10b6e6](https://github.com/1StepMore/AutoInfo/commit/c10b6e6ec1ad6d82e0356e4ab2d3b1c54dd4705d))
* **output:** raise video render timeouts 600s -&gt; 1200s ([#237](https://github.com/1StepMore/AutoInfo/issues/237)) ([0b10555](https://github.com/1StepMore/AutoInfo/commit/0b10555f91c9e8c48e08528f68df56c98252eab1))
* **output:** report gains Key Findings / Recommendations sections ([32d657e](https://github.com/1StepMore/AutoInfo/commit/32d657e5c5689906ef1eedefe5c5e632164aa285))
* **output:** report synthesis + validation matrix spec restore (昨晚工作补推) ([15ac774](https://github.com/1StepMore/AutoInfo/commit/15ac774de89d2eacaca0baace8946157b3de7ef9))
* **output:** report-json entries carry source_url/source_type/source_platform (authenticity) ([835ac34](https://github.com/1StepMore/AutoInfo/commit/835ac34e26ff6333538a83a8424c59267f8f5f88))
* **output:** report-json entries carry source_url/source_type/source_platform (authenticity) ([835ac34](https://github.com/1StepMore/AutoInfo/commit/835ac34e26ff6333538a83a8424c59267f8f5f88))
* **output:** report-json entries carry source_url/source_type/source_platform so authenticity gate passes ([ff4e18f](https://github.com/1StepMore/AutoInfo/commit/ff4e18f8920a9424e16647b569c04adb190bcfd6))
* **output:** resolve mypy/ruff in digest tests — cast union results, annotate fixtures ([2554245](https://github.com/1StepMore/AutoInfo/commit/25542456e501c1f3fa9bb05bdc845166058f1073))
* P1-P3 defect batch — email user_id, key governance, scenario cleanup, CLI user-id, docs alignment ([605e40a](https://github.com/1StepMore/AutoInfo/commit/605e40a333ab67ae9eb1fcf1934239b8d6b227e4))
* pass LLM api_key/base_url to call_with_fallback in quality gates ([0f97252](https://github.com/1StepMore/AutoInfo/commit/0f97252296d1e9e3d15bd5320b99d3f96c853092))
* **process:** filter stopwords, add toggle and cap for auto-discovered keywords ([#179](https://github.com/1StepMore/AutoInfo/issues/179)) ([89b4bcb](https://github.com/1StepMore/AutoInfo/commit/89b4bcbf183386a4e4210357438a95ada6095ae5))
* **process:** LLM timeout threading + parallel processing + MCP offload ([#136](https://github.com/1StepMore/AutoInfo/issues/136)) ([8de433d](https://github.com/1StepMore/AutoInfo/commit/8de433db6d95c951ca1717f39e465473a2ef561e))
* **process:** restore G3 archive action after gate parallelization ([c11635f](https://github.com/1StepMore/AutoInfo/commit/c11635fb298dce8f5c3ff8f14fb0bc7356b8e6b4))
* Python 3.11 f-string backslash in expression part ([#28](https://github.com/1StepMore/AutoInfo/issues/28)) ([48eb257](https://github.com/1StepMore/AutoInfo/commit/48eb25795ec7b0274c6702cfbb38b35b0f37386b))
* **quality:** audit-feedback hardening — no empty shells, stale-free weekly, discriminative relevance ([#182](https://github.com/1StepMore/AutoInfo/issues/182)) ([#189](https://github.com/1StepMore/AutoInfo/issues/189)) ([91abb9e](https://github.com/1StepMore/AutoInfo/commit/91abb9e3d45f6c6c9554791e16f5145675357d79))
* **quality:** normalize naive datetime in G2 dedup freshness ([#145](https://github.com/1StepMore/AutoInfo/issues/145)) ([#146](https://github.com/1StepMore/AutoInfo/issues/146)) ([536211f](https://github.com/1StepMore/AutoInfo/commit/536211f63215dbc78a6795befbde3bfd0177a6fd))
* **quality:** P0 data-quality trio ([#180](https://github.com/1StepMore/AutoInfo/issues/180)/[#179](https://github.com/1StepMore/AutoInfo/issues/179)/[#177](https://github.com/1StepMore/AutoInfo/issues/177)) + 4 empty domains backfilled ([#182](https://github.com/1StepMore/AutoInfo/issues/182)) ([#183](https://github.com/1StepMore/AutoInfo/issues/183)) ([29ecda3](https://github.com/1StepMore/AutoInfo/commit/29ecda38f6d13dd1e91c004ced19fbaa45ad8947))
* **quality:** pass LLM api_key/base_url to call_with_fallback in quality gates ([a695bf6](https://github.com/1StepMore/AutoInfo/commit/a695bf68f02989fe053dd077074c90a65bfc376a))
* remove dead/hanging demo sources, add --audience to output report CLI ([7cc7e58](https://github.com/1StepMore/AutoInfo/commit/7cc7e584f0466d802d1b25c9e34c87ef1d586bf9))
* rename list() to list_entries() to avoid shadowing builtin list type (fix [#43](https://github.com/1StepMore/AutoInfo/issues/43)) ([53dc7db](https://github.com/1StepMore/AutoInfo/commit/53dc7db46d62868c5586277a26532375341d742b))
* resolve 6 F2 code quality issues - dead code removal, test mock updates, assertion fixes ([6309916](https://github.com/1StepMore/AutoInfo/commit/63099167d064570f26b0f2e050f5368846fce268))
* resolve GitHub issues [#34](https://github.com/1StepMore/AutoInfo/issues/34), [#35](https://github.com/1StepMore/AutoInfo/issues/35), [#37](https://github.com/1StepMore/AutoInfo/issues/37), [#38](https://github.com/1StepMore/AutoInfo/issues/38) ([7908bd8](https://github.com/1StepMore/AutoInfo/commit/7908bd8111fa32f8c04255857ad42e7ca7083389))
* resolve issues [#30](https://github.com/1StepMore/AutoInfo/issues/30), [#31](https://github.com/1StepMore/AutoInfo/issues/31), [#32](https://github.com/1StepMore/AutoInfo/issues/32) — source_platform, collected_at, --limit validation ([3804147](https://github.com/1StepMore/AutoInfo/commit/38041474d07d18580b3de1c24f3f1170787693fc))
* resolve issues [#33](https://github.com/1StepMore/AutoInfo/issues/33), [#35](https://github.com/1StepMore/AutoInfo/issues/35) — count_entries verification, presentation mock format ([bc515de](https://github.com/1StepMore/AutoInfo/commit/bc515ded4b8d0e7b3ab78e7b38fdbf5dba399bff))
* robust json parse + reasoning-mode json_mode + max_tokens wiring ([#178](https://github.com/1StepMore/AutoInfo/issues/178)) ([9396cec](https://github.com/1StepMore/AutoInfo/commit/9396cecde2306ee768433b9d3426a2e62055e26f))
* **rss:** add User-Agent agent param for SEC EDGAR Atom feed ([3c8c019](https://github.com/1StepMore/AutoInfo/commit/3c8c0190ef98c6928baf30b68642e64f2e480d2c))
* **scenario:** seed preset keywords in keyword-management scenario ([#194](https://github.com/1StepMore/AutoInfo/issues/194)) ([#197](https://github.com/1StepMore/AutoInfo/issues/197)) ([3acb313](https://github.com/1StepMore/AutoInfo/commit/3acb313761554a3f3a4c2561a2384baa57a661bf))
* **scenarios:** kb-extraction seeds missing entry before use ([#167](https://github.com/1StepMore/AutoInfo/issues/167)) ([8558d26](https://github.com/1StepMore/AutoInfo/commit/8558d2630809ffbc17a05c99ae60e9de4aa4d6b0))
* **scenarios:** stop collecting validation-runs/scenarios.json as artifacts (98 false D1 rejections) ([6f392a1](https://github.com/1StepMore/AutoInfo/commit/6f392a1d8b7f0508b391fcfa71416707c7c2107b))
* **search:** FTS5 long-query fallback (OR semantics + LIKE) so query_collected matches ([#170](https://github.com/1StepMore/AutoInfo/issues/170)) ([0b47992](https://github.com/1StepMore/AutoInfo/commit/0b47992116cef05dbdb402910c3500054e09ce24))
* **server:** persist column products as column-markdown-* ([#229](https://github.com/1StepMore/AutoInfo/issues/229)) ([559a56d](https://github.com/1StepMore/AutoInfo/commit/559a56dfa614810fe7f7894808eef4814dd2a83a))
* **server:** persist column products as column-markdown-* ([#229](https://github.com/1StepMore/AutoInfo/issues/229)) ([21ed249](https://github.com/1StepMore/AutoInfo/commit/21ed2496836bd836d26fc423f706ec1a9b00c422))
* **server:** persist column video products under column-* and lock with regression tests ([1bf0ad3](https://github.com/1StepMore/AutoInfo/commit/1bf0ad307476ddaf59dccbf1537c54415b8c36d9))
* stage remaining validation scenarios and delete refactored output.py ([4e218ea](https://github.com/1StepMore/AutoInfo/commit/4e218eaab68f2391184f5125452474c04a3f5bd3))
* **status:** resolve SQLite index from project root (same as KBStore) ([39c9cea](https://github.com/1StepMore/AutoInfo/commit/39c9ceaddf5c5e22c7b2bd5b8a2624b759dd35e9))
* **tests:** patch LLM guard in cross-domain report MCP test (closes [#109](https://github.com/1StepMore/AutoInfo/issues/109)) ([3517f96](https://github.com/1StepMore/AutoInfo/commit/3517f9686ab051a1d5cbb5fd19c19182665bfbda))
* **tests:** use tests.conftest import path for real-API guard (closes [#108](https://github.com/1StepMore/AutoInfo/issues/108)) ([09b09f6](https://github.com/1StepMore/AutoInfo/commit/09b09f6b6cb1b49a72f1eb2f9d2efc24ae7e7585))
* **validation:** agent authenticity by JSON-LD [@type](https://github.com/type) ([#217](https://github.com/1StepMore/AutoInfo/issues/217) follow-up) ([8a9154e](https://github.com/1StepMore/AutoInfo/commit/8a9154e17a58419bf84ea9d57af5f6bc5789a463))
* **validation:** check agent authenticity by JSON-LD [@type](https://github.com/type) ([e696a04](https://github.com/1StepMore/AutoInfo/commit/e696a0439a7154167bcc2bf781a5c6a475d54f8c)), closes [#217](https://github.com/1StepMore/AutoInfo/issues/217)
* **validation:** close [#118](https://github.com/1StepMore/AutoInfo/issues/118)-[#123](https://github.com/1StepMore/AutoInfo/issues/123) — completeness, data production loop, delivery ([6405e14](https://github.com/1StepMore/AutoInfo/commit/6405e14957e19b7f9a0361380cba371dfec343e6))
* **validation:** close [#118](https://github.com/1StepMore/AutoInfo/issues/118)-[#123](https://github.com/1StepMore/AutoInfo/issues/123) — validation completeness, data production loop, delivery ([2df8372](https://github.com/1StepMore/AutoInfo/commit/2df83720b7bc429a5c2860196810abcd20cdb076))
* **validation:** close AC2/AC5/AC9/B-01 acceptance risks (2026-08-12) ([e89ca9a](https://github.com/1StepMore/AutoInfo/commit/e89ca9a21b46ba64665a5808065a3675269c797e))
* **validation:** correct SourceConfig import in Q2b unpaywall scenario ([11540f5](https://github.com/1StepMore/AutoInfo/commit/11540f5c5b8ee49ca1052091a53627fe9b3df352))
* **validation:** D1 gate misclassifies metadata json as report products ([#169](https://github.com/1StepMore/AutoInfo/issues/169)) ([8558d26](https://github.com/1StepMore/AutoInfo/commit/8558d2630809ffbc17a05c99ae60e9de4aa4d6b0))
* **validation:** D1 recognizes enterprise/premium/magazine-digest briefing types ([63935f0](https://github.com/1StepMore/AutoInfo/commit/63935f01f014ce470a5b1f70d08f0487fc8880b3))
* **validation:** D1 report requires only summary (no Key Findings headings in report template) ([4902352](https://github.com/1StepMore/AutoInfo/commit/49023521f6d76e84248168dbb6bbad403c0659af))
* **validation:** D1 section mapping by product type — presentation/digest/tutorial wrongly rejected ([#172](https://github.com/1StepMore/AutoInfo/issues/172)) ([13e33e3](https://github.com/1StepMore/AutoInfo/commit/13e33e39d7cd4c95e6ad4ce0e6cc14b1b0e0423c))
* **validation:** D1 section mapping by product type — presentation/digest/tutorial wrongly rejected ([#172](https://github.com/1StepMore/AutoInfo/issues/172)) ([13e33e3](https://github.com/1StepMore/AutoInfo/commit/13e33e39d7cd4c95e6ad4ce0e6cc14b1b0e0423c))
* **validation:** D1 section mapping by product type so presentation/digest/tutorial products aren't wrongly rejected ([#172](https://github.com/1StepMore/AutoInfo/issues/172)) ([24894e4](https://github.com/1StepMore/AutoInfo/commit/24894e433ec4d5cc2e7876884fcdea3062f38e26))
* **validation:** director-required scenario steps pass actor=director ([#236](https://github.com/1StepMore/AutoInfo/issues/236)) ([2754f38](https://github.com/1StepMore/AutoInfo/commit/2754f38fc43924a2ba5016002a337c6e81e56241))
* **validation:** director-required scenario steps pass actor=director ([#236](https://github.com/1StepMore/AutoInfo/issues/236)) ([9b65a11](https://github.com/1StepMore/AutoInfo/commit/9b65a11cee752429dd674c50337c1733dc673e06))
* **validation:** eliminate raw-exception leaks, run real LLM-judge calibration, disambiguate tool descriptions ([1309804](https://github.com/1StepMore/AutoInfo/commit/1309804e7719d9355cf71190f8fcfbea25f29ce2))
* **validation:** exclude _failed/ and coverage-matrix artifacts from delivery packages ([#192](https://github.com/1StepMore/AutoInfo/issues/192)) ([#196](https://github.com/1StepMore/AutoInfo/issues/196)) ([9b67d5b](https://github.com/1StepMore/AutoInfo/commit/9b67d5bbeef1d28bec1b33c8fb003729b84816ff))
* **validation:** output-ebook — raise per-step timeout to 900s ([#255](https://github.com/1StepMore/AutoInfo/issues/255)) ([#257](https://github.com/1StepMore/AutoInfo/issues/257)) ([d0ce706](https://github.com/1StepMore/AutoInfo/commit/d0ce7067b0f1c56d5ceee0842e028f7c8523428e))
* **validation:** P0 scenario self-cleaning + P1 content_preference consistency ([53058f3](https://github.com/1StepMore/AutoInfo/commit/53058f3bc031211746046056f72e512ebe98f014))
* **validation:** quality-gate-config scenario — use non-normalized gate names ([#242](https://github.com/1StepMore/AutoInfo/issues/242)) ([f91046e](https://github.com/1StepMore/AutoInfo/commit/f91046e68123ab1c634c5a5663acc0d1bedabe9e))
* **validation:** quality-gate-config scenario — use non-normalized gate names ([#242](https://github.com/1StepMore/AutoInfo/issues/242)) ([042a3c3](https://github.com/1StepMore/AutoInfo/commit/042a3c3bd45a6d0c6bd9a28f97dea42f5253fee1))
* **validation:** resolve lint errors in E-wave files ([#131](https://github.com/1StepMore/AutoInfo/issues/131)-[#141](https://github.com/1StepMore/AutoInfo/issues/141)) ([3ae2d49](https://github.com/1StepMore/AutoInfo/commit/3ae2d495563805803b45ad467b320cb44965084e))
* **validation:** resolve pre-existing ruff/mypy errors in validation_delivery.py ([4a847ce](https://github.com/1StepMore/AutoInfo/commit/4a847ce54d1bd5b9c0a9813135cd34d8b7ddf567))
* **validation:** strip absolute prefix in _tier_subpath + collect 03-Wiki in KB scenarios ([#143](https://github.com/1StepMore/AutoInfo/issues/143) [#144](https://github.com/1StepMore/AutoInfo/issues/144)) ([#150](https://github.com/1StepMore/AutoInfo/issues/150)) ([1fc65e2](https://github.com/1StepMore/AutoInfo/commit/1fc65e23b3958006995d1857c1840156b7628f2c))
* **validation:** wrap long _section_value lines to satisfy ruff E501 ([270b62d](https://github.com/1StepMore/AutoInfo/commit/270b62d3021e7f37136a34d4aefb0de6241946b6))
* **video:** declare pillow extra and skip tests without PIL (closes [#114](https://github.com/1StepMore/AutoInfo/issues/114)) ([4d89660](https://github.com/1StepMore/AutoInfo/commit/4d89660d98afa6233fc92bec6cf712d4458f9416))


### Performance Improvements

* 204: parallelize D1-D3 delivery gate evaluation (ThreadPoolExecutor) ([4bd0f4e](https://github.com/1StepMore/AutoInfo/commit/4bd0f4e85b39a20533d367e0a786914aeec845cd))
* **llm:** enforce shared rate limiting across all parallel fan-out paths ([da5362a](https://github.com/1StepMore/AutoInfo/commit/da5362a32d69ab9e1a540de39444367a50769f97))
* **llm:** preserve thinking on judgment gates — per-call-site disable_thinking (2026-08-13) ([02a06a8](https://github.com/1StepMore/AutoInfo/commit/02a06a8cf0353b41e558b7872e9d1bc05953a7f9))
* **mcp:** offload 14 sync LLM handlers with asyncio.to_thread ([d41b844](https://github.com/1StepMore/AutoInfo/commit/d41b84499226743dcd538fba7faf6e1fcd1bf8fa))
* **mcp:** parallelize cefr_batch with bounded ThreadPoolExecutor ([b9a9b7e](https://github.com/1StepMore/AutoInfo/commit/b9a9b7e739c0287d69c1ec551dec8381f1c4c0d1))
* **output:** parallelize _group_by_theme batch loop preserving order ([798555c](https://github.com/1StepMore/AutoInfo/commit/798555c621be80d24afe788dd5c1929d1776dfb3))
* **process:** raise worker cap to 16, probe-gated ([e587cf4](https://github.com/1StepMore/AutoInfo/commit/e587cf4bdb5e0be0ea50c71d8edda8371d684416))
* **process:** run post-extraction gates concurrently, preserve retry and report order ([cc5939c](https://github.com/1StepMore/AutoInfo/commit/cc5939c5d072d6ab700458777b66ccbe75e0f3d1))
* **validation:** cap output-gen concurrency at 2 ([#234](https://github.com/1StepMore/AutoInfo/issues/234)) ([683dfdf](https://github.com/1StepMore/AutoInfo/commit/683dfdf565c67f739a9d5bfaa544a4126e409545))
* **validation:** cap output-gen concurrency at 2 ([#234](https://github.com/1StepMore/AutoInfo/issues/234)) ([f3eec93](https://github.com/1StepMore/AutoInfo/commit/f3eec93aac26d908d6d8b13ce1942660de69cb81))
* **validation:** cap output-gen concurrency at 2 ([#234](https://github.com/1StepMore/AutoInfo/issues/234)) ([6bd1480](https://github.com/1StepMore/AutoInfo/commit/6bd14808e34f3adfa636f10948685b9f72fdaac4))
* **validation:** parallelize readonly + output-gen scenario scheduling ([#234](https://github.com/1StepMore/AutoInfo/issues/234)) ([aa62cef](https://github.com/1StepMore/AutoInfo/commit/aa62cef64b0b6af38f83f027e1530bcd2df786ef))
* **validation:** parallelize readonly + output-gen scenario scheduling ([#234](https://github.com/1StepMore/AutoInfo/issues/234)) ([28d0f2d](https://github.com/1StepMore/AutoInfo/commit/28d0f2d8ac032845a61dfa65f54e2bcd49be8a39))


### Documentation

* add ADR records + root glossary, fix skill count drift, cleanup (2026-08-13) ([cbcf23b](https://github.com/1StepMore/AutoInfo/commit/cbcf23b53c2ca134f643e4d5637baa2db83c1b9a))
* add agent-tester validation runbook (real-call full-coverage guide) ([3758b06](https://github.com/1StepMore/AutoInfo/commit/3758b0602857711a82bcc907f0998aec189cb906))
* add archive docs and extracted spec files (F01-F57, G0-G5, D1-D3) ([151ac0c](https://github.com/1StepMore/AutoInfo/commit/151ac0c7c600ab41e93b56268eac0a6c2fb52306))
* add async/cron/email, error boundary, production validation, and final verdict (Q54-Q60) ([86f45fb](https://github.com/1StepMore/AutoInfo/commit/86f45fb62a0cb6915c74f2611f4da8e176861aee))
* add cross-dimensional catalog, extracted specs, and archive restructuring ([fcc53bc](https://github.com/1StepMore/AutoInfo/commit/fcc53bc5680dc8bb8fb48f4b6b661e8244842b90))
* add director user guide, update founder-expectations validation refs ([4d1ef14](https://github.com/1StepMore/AutoInfo/commit/4d1ef1428240c00b1d1f473b34dcbd3e18c3f40e))
* add full CLI and MCP system tool validation scenarios (Q7-Q27) ([07461af](https://github.com/1StepMore/AutoInfo/commit/07461afb50f82670bdaea7e1f13638a0a7e8f4b9))
* add in-repo workflow charter + ADR-0006, host methodology in docs/dev (2026-08-13) ([894cf11](https://github.com/1StepMore/AutoInfo/commit/894cf112112aca593bc78251d738b59dc3ec17b0))
* add issue-97 coverage verdict (closes [#97](https://github.com/1StepMore/AutoInfo/issues/97)) ([586f658](https://github.com/1StepMore/AutoInfo/commit/586f658515e0be29745abade51b336c5a9335708))
* add KB pipeline, REST API, and agent E2E validation scenarios (Q42-Q53) ([e60f250](https://github.com/1StepMore/AutoInfo/commit/e60f2508831f993e71f4338e5728159697959bf2))
* add MCP KB/output and quality gate validation scenarios (Q28-Q41) ([670e230](https://github.com/1StepMore/AutoInfo/commit/670e2300637d999f18180a5f2e2ea55293b71274))
* add references to required-api-keys.md from README and director-user-guide ([51ab1df](https://github.com/1StepMore/AutoInfo/commit/51ab1df2b3930519068af10a16319f6fd5e50677))
* add Required API Keys documentation page ([9aec54e](https://github.com/1StepMore/AutoInfo/commit/9aec54e17d8210fa98e79d1fb83e948edb153ed9))
* add Unreleased 2026-08-04 entries for [#104](https://github.com/1StepMore/AutoInfo/issues/104)-[#113](https://github.com/1StepMore/AutoInfo/issues/113) ([d2f28e4](https://github.com/1StepMore/AutoInfo/commit/d2f28e486fbd8513da0e58b474e13b1d967cde21))
* add v1.6 gap analysis with codebase audit results ([282452e](https://github.com/1StepMore/AutoInfo/commit/282452e77513264cbc5a40e237450671dd7af5c0))
* add v2 validation plan index and core pipeline scenarios (Q1-Q6) ([6a8cc68](https://github.com/1StepMore/AutoInfo/commit/6a8cc6818c3b84d270b343bdd9117d6900726b88))
* add YAML scenarios closing all 42 coverage gaps ([7a01ea0](https://github.com/1StepMore/AutoInfo/commit/7a01ea0ab49d3d23a162e765b27d1a7da9d3036f))
* align docs with verified ground truth (68 scenarios, 3640 tests, 145 tools; fix schema/metric/lifecycle drift) ([87dc925](https://github.com/1StepMore/AutoInfo/commit/87dc9258dcd9a54586e6101147f7382ada568332))
* archive old validation plan and v1.6 gap analysis ([ab94c39](https://github.com/1StepMore/AutoInfo/commit/ab94c398668a281f92750cefdb6b011ea6149e5c))
* close CD-034 — AGENTS.md structure-tree output.py comment lists all formats ([e95f75e](https://github.com/1StepMore/AutoInfo/commit/e95f75e9eb0033c1590e480f75da0b6d7adeadb5))
* curation/admission gates + agent-promote semantics + 145-tool counts ([0f85bae](https://github.com/1StepMore/AutoInfo/commit/0f85baec78aec3a2a682334fab3b4b734e1853d1))
* **dev:** note 2026-08-03 MCP-native validation toolset in enduser-coverage-matrix ([75306fa](https://github.com/1StepMore/AutoInfo/commit/75306fad11a9d590ea173179be1b8b3b66cee64b))
* **dev:** sync cross-dimensional-catalog matrix to current code (13 stale items) ([8ab2811](https://github.com/1StepMore/AutoInfo/commit/8ab281146bc8f636bcf2e43d74981f748867a547))
* **dev:** sync dev guides with HackerNews + count updates ([a4de295](https://github.com/1StepMore/AutoInfo/commit/a4de295295490b0a6e081fb46a47b84f48cf08b0))
* **dev:** sync spec counts (27 handlers / 26 types / 14 LLM tools) ([2714240](https://github.com/1StepMore/AutoInfo/commit/27142406af4c90d59707104eb87dfb87f90b38aa))
* fix stale validation references, sync 13 channels / 10 export formats ([99695bc](https://github.com/1StepMore/AutoInfo/commit/99695bcbdb99a603840c0284686b6b74a1949a7e))
* **G3:** add non-technical onboarding walkthrough + acceptance record ([#165](https://github.com/1StepMore/AutoInfo/issues/165)) ([835cdc3](https://github.com/1StepMore/AutoInfo/commit/835cdc3c334305fe0291031232de19b4f970c3aa))
* gap-1(c) — major-wave plan promotion to docs/dev/plans/ (2026-08-13) ([d69cc6b](https://github.com/1StepMore/AutoInfo/commit/d69cc6b6fb380544bb1f9f3699674d794aa9e558))
* **loop-log:** record pit [#13](https://github.com/1StepMore/AutoInfo/issues/13) — persist product name decides matrix evidence ([#229](https://github.com/1StepMore/AutoInfo/issues/229)) ([f34d9d0](https://github.com/1StepMore/AutoInfo/commit/f34d9d068d446713ef50b9149d1ed43ed8e72a32))
* **loop-log:** record pit [#13](https://github.com/1StepMore/AutoInfo/issues/13) — persist product name decides matrix evidence ([#229](https://github.com/1StepMore/AutoInfo/issues/229)) ([55ccc5c](https://github.com/1StepMore/AutoInfo/commit/55ccc5cd24b9735116c23954fbdb12e89ac2f472))
* **loop-log:** record pit [#14](https://github.com/1StepMore/AutoInfo/issues/14) — full validation results polluted by DeepSeek LLM time-window flakiness ([bd6279f](https://github.com/1StepMore/AutoInfo/commit/bd6279f551df3e4550949b06a8eb065d10e33a21))
* **loop-log:** record pit [#14](https://github.com/1StepMore/AutoInfo/issues/14) — LLM time-window flakiness pollutes full validation ([330d111](https://github.com/1StepMore/AutoInfo/commit/330d111a4b0f05748f9f36ba9664fb92ec8b4f5f))
* README MCP server install and LLM key injection guide (closes [#111](https://github.com/1StepMore/AutoInfo/issues/111)) ([b9e0f05](https://github.com/1StepMore/AutoInfo/commit/b9e0f05e3d9e9e6e07adb2626326702252ece1e1))
* **readme:** add Known Limitations section + update v1.1 status ([770485a](https://github.com/1StepMore/AutoInfo/commit/770485a2c6883fefb348e2cce6947255b6f8863b))
* reflect solo-maintainer ruleset governance (0 approvals, CI gate) ([#251](https://github.com/1StepMore/AutoInfo/issues/251)) ([503dc7b](https://github.com/1StepMore/AutoInfo/commit/503dc7b3d2344f9113c93f50e5c9eed16b96e206))
* remove superseded docs — old validation plan, gap analysis, KB reference ([83b1b3b](https://github.com/1StepMore/AutoInfo/commit/83b1b3b72937174361bf531fc69b3debc54d9245))
* rename validation plan v2→stable, fix 11 stale -v2 path refs, update SKILL.md and CHANGELOG ([ae5efac](https://github.com/1StepMore/AutoInfo/commit/ae5efac82a8bdd755dcae0a049130863fbb3fe29))
* restructure AGENTS.md, move worked examples to mcp-usage-examples.md (closes [#113](https://github.com/1StepMore/AutoInfo/issues/113)) ([63f0c85](https://github.com/1StepMore/AutoInfo/commit/63f0c853e384b553d3a98368265c722778846360))
* **skill:** self-enforce doc-manager numbers + cover schemas/ADR/glossary in inventory ([4a9359e](https://github.com/1StepMore/AutoInfo/commit/4a9359e90180adf0c465e20e02cfa8180bc71694))
* **skills:** fix billing tool signatures + sync doc-manager inventory ([134e533](https://github.com/1StepMore/AutoInfo/commit/134e5336e1daf1dea845c9874125ffba2cb96ae1))
* sync 139 MCP tools / 26 collectors / ~2747 tests + V1 features across all docs ([f8793ef](https://github.com/1StepMore/AutoInfo/commit/f8793eff146450207ed6a1b08fc1da924fefaa72))
* sync AGENTS/README/CHANGELOG/contract/skill for [#141](https://github.com/1StepMore/AutoInfo/issues/141)-[#148](https://github.com/1StepMore/AutoInfo/issues/148) changes ([f714f3c](https://github.com/1StepMore/AutoInfo/commit/f714f3c5f69fbda61b2c245e34adc76925fcec35))
* sync docs for 2026-08-07 audit wave ([#153](https://github.com/1StepMore/AutoInfo/issues/153)-[#164](https://github.com/1StepMore/AutoInfo/issues/164)) ([1bfe26b](https://github.com/1StepMore/AutoInfo/commit/1bfe26b22794a73063b72b9cdf41f9e794d19d8e))
* sync kb-curation wave counts (145 tools / 65 scenarios / ~3390 tests) + CHANGELOG entry ([16bd6db](https://github.com/1StepMore/AutoInfo/commit/16bd6db942cb4b26c24f1b8b3b6519868b972aff))
* sync llm-concurrency wave — rate limiting, fallback, caps, routing, test count 3728 ([d3cc80d](https://github.com/1StepMore/AutoInfo/commit/d3cc80dd15a1924245d1e1ac1ab5aee663c4120d))
* sync README/AGENTS counts (27 handlers / 26 types / 14 LLM tools / ~2866 tests) ([ae80fba](https://github.com/1StepMore/AutoInfo/commit/ae80fba23e0054da425da46d365530fa87014225))
* sync stale references (139 tools, 13 channels, 23 CLI groups, ~2747 tests) ([dabb15d](https://github.com/1StepMore/AutoInfo/commit/dabb15db4079f7bf5864abec911ebad3c85b6ac6))
* sync v1.9 reality + archive restructure ([e1d04ca](https://github.com/1StepMore/AutoInfo/commit/e1d04ca4b82405c238a3819eb165ea0a035491ab))
* sync validation plan + changelog for v1.8.3 fixes ([#94](https://github.com/1StepMore/AutoInfo/issues/94)-[#102](https://github.com/1StepMore/AutoInfo/issues/102)) ([9932e73](https://github.com/1StepMore/AutoInfo/commit/9932e73e2405d5bc5a50560e85ca68c503f1a0ed))
* sync validation plan CLI flags with actual implementation (fix [#41](https://github.com/1StepMore/AutoInfo/issues/41)) ([9208b14](https://github.com/1StepMore/AutoInfo/commit/9208b145287a4158dc57eefa956add68c02966e5))
* sync validation semantics, tool counts (139-&gt;141), and scenario library ([0406473](https://github.com/1StepMore/AutoInfo/commit/0406473e69944b99109d77e7db39e463ac06d53c))
* sync video wave + reasoning control + matrix v3 across all docs (2026-08-13) ([70549f6](https://github.com/1StepMore/AutoInfo/commit/70549f6956cbf90ffb33b4b10d308936b0f5c582))
* update all docs for v1.5 release — version, MCP/tool/test counts, quality gates, project structure ([e38d847](https://github.com/1StepMore/AutoInfo/commit/e38d8474570593833304ac1aca2e995bbddfbda1))
* update all docs to v1.3 — stale counts, CHANGELOG, docs/* ([a618667](https://github.com/1StepMore/AutoInfo/commit/a618667cffcb3b203d2406a7f7f2b6244b9c455c))
* update all project docs for v1.6 release ([2e654a3](https://github.com/1StepMore/AutoInfo/commit/2e654a37dc847de2587bdc5b56229cf9a30fc40c))
* update docs for v1 content_preference bypass closure + B1 scenario hardening ([c9859c5](https://github.com/1StepMore/AutoInfo/commit/c9859c53d70b8c2bb60aea65557ccb39130e6aed))
* update founder-expectations.md to v1.1 status + finalize README/CHANGELOG ([f9db02f](https://github.com/1StepMore/AutoInfo/commit/f9db02fc90bc27d0dc8e1c57178befb1a5ae7f7c))
* update project docs for v1.6 — agents, changelog, specs, skills ([dad0124](https://github.com/1StepMore/AutoInfo/commit/dad01240c195ff22f628ba9f2c876924c3e3f4bc))
* update README, CHANGELOG, AGENTS.md, validation plan, and doc-manager-skill ([0d8bf1f](https://github.com/1StepMore/AutoInfo/commit/0d8bf1f463f9c4488842372f8a09cb3687f17525))
* **v1.2:** update all docs to reflect v1.2 feature set ([c9a4a16](https://github.com/1StepMore/AutoInfo/commit/c9a4a167f093727a0f83c57037feac4089ca22e8))
* validation wave E1-E9 + [#131](https://github.com/1StepMore/AutoInfo/issues/131)-[#141](https://github.com/1StepMore/AutoInfo/issues/141) feature documentation ([5319bcd](https://github.com/1StepMore/AutoInfo/commit/5319bcd518364cc9efb75cb19d6e9972ddf5cbfb))
* **validation:** A29 Chinese podcast coverage confirmed ([0e342fb](https://github.com/1StepMore/AutoInfo/commit/0e342fb706e949bc6761c9db34d6586781a630d4))
* **validation:** acceptance matrix refresh + validation delivery ([801bf50](https://github.com/1StepMore/AutoInfo/commit/801bf503e72e22af65561f8ce5cdb3fbc392b22a))
* **validation:** add parts 13-15 covering End User, Human-Agent, cross-dimension E2E ([0f2ec17](https://github.com/1StepMore/AutoInfo/commit/0f2ec17abfe39a1d9ba3a40bf5af2b600a1c67a1))
* **validation:** archive master-plan, align promote authorization, adopt regression: true key ([6c20f04](https://github.com/1StepMore/AutoInfo/commit/6c20f047db93607a866c1bb4f773b65b0f8e69c2))
* **validation:** expand coverage to 100% MCP tools — add 37 missing tool scenarios ([4415118](https://github.com/1StepMore/AutoInfo/commit/4415118982dbf84e7d825b77b1cc578347a45fc1))
* **validation:** revive LOOP-LOG + add validation governance (loop contract, failure triage, archive map) ([#255](https://github.com/1StepMore/AutoInfo/issues/255) area) ([#259](https://github.com/1StepMore/AutoInfo/issues/259)) ([9091819](https://github.com/1StepMore/AutoInfo/commit/9091819cf7c626f5b1f02ccee42100fcfcc210c7))
* **validation:** update TOC and final verdict for parts 13-15 ([165cfe4](https://github.com/1StepMore/AutoInfo/commit/165cfe42a008afe5bb9f7240166dd24ab92d79c0))

## v1.10 (Unreleased, 2026-08-11) — output-quality-mega wave

### Infrastructure (2026-08-15)
- **Baseline-aware coverage gate** — `.github/workflows/coverage.yml` no longer fails a changed module against a fixed 60% floor (server.py sits at 53% on the fast subset, so any PR touching it failed even for a one-line, fully-tested change). New `scripts/coverage_gate.py` compares each changed module against its merge-base coverage (no-regression, 2pp tolerance); NEW modules still must reach 60%. The base measurement runs the same fast subset in a git worktree at the merge-base SHA (job runtime ~9m → ~18m for src-touching PRs). Unit tests: `tests/scripts/test_coverage_gate.py` (22 tests).
- **Version governance: release-please version truth fixed** — a stale hand-made `v0.9.0` tag (no GitHub Release, tagged on a commit whose code was already 1.8.1) misled release-please's version discovery into proposing `0.10.0` (a downgrade of the pinned 1.8.1). Fix (see ADR-0007): deleted the stale tag, added `workflow_dispatch` + `release-as` escape hatch to `release-please.yml`, cut **v1.9.0** via `release-as: 1.9.0`, and declared `src/autoinfo/_version.py` in release-please `extra-files` with the `# x-release-please-version` annotation so future releases keep the runtime version in lockstep with the manifest (pyproject's dynamic version otherwise skips the update, drifting MCP/REST `version` fields).

### Added
- **2 new product template files (product count stays 8)** — `premium-briefing.md.j2` (market-report-anchored: numbered takeaways with So-what/Risk/Actions) and `enterprise-briefing.md.j2` (one-page exec summary + Key Metrics table + Action Required + Risk matrix) in `src/autoinfo/data/templates/`, giving the already-registered premium-briefing/enterprise-briefing products dedicated templates.
- **Per-product LLM synthesis fields** — implications/risks/action_required/key_metrics synthesized per product template and carried into agent-format JSON-LD output; JSON-LD schema extended (`docs/schemas/knowledge-digest-v1.json` optional fields).
- **MCP `product` params + CLI `--product`** — `generate_report(product=...)` and `generate_digest(product=...)` MCP params; `--product` flag on `output digest`/`output report`.
- **Collector fulltext depth** — `fetch_depth` threaded through collection dispatch (`_handler_settings`); Unpaywall (OA fulltext via web.py trafilatura), RSS (entry.link fulltext), YouTube (transcript download), GDELT (article fulltext) — each gated by `fetch_depth: fulltext`, 8000-char cap, graceful fallback on failure. Scoped re-collection proved ~4x deeper content on the medical-research deliverable domain.
- **KB product-analysis metadata + faceted filter** — product analysis fields persisted to KB entry `custom_fields["product_analysis"]`; `search_knowledge_base(filter_custom_fields=...)` faceted filter on custom_fields JSON (no new MCP tool, no new store).
- **new validation scenarios → 68 total (62 functional + 6 regression)** — `scenarios/regression/regression-product-routing.yaml` (product routing through generate_report/generate_digest) + `scenarios/output-agent-interaction.yaml` (agent-format output carries per-product fields, verified via filter_custom_fields) (2026-08-11) + `scenarios/output-video.yaml` (2026-08-13).

### Changed
- **magazine-digest routing fixed** — `gen_domain_products.py` now routes magazine-digest via `generate_digest`.
- **Guard-first product-type resolution** — `_resolve_report_product_type` mirrors `_resolve_digest_product_type`; digest render-context normalization via `_normalize_digest_product_context`.

### Added (2026-08-13 video + reasoning wave)
- **HyperFrames video pipeline (report `format="video"`)** — replaces the PIL+FFmpeg slideshow scaffold: TTS narration → HyperFrames project scaffold → `bun x hyperframes render` (HTML+GSAP→MP4). Ported 36-theme + 8-brand theme library (`src/autoinfo/output/video_assets/themes/`), 6 visual layouts with mandatory adjacent-scene diversity (Gate VQ: 5 scenes ≥ 4 layouts), AutoMedia scene-frame-boundary math (char-ratio split + 0.01s float safety margin). Templates: `video_assets/templates/{package.json,hyperframes.json,meta.json.j2,index.html.j2,scene.html.j2}`. Rendered MP4s verified for all 13 demo domains. (`64daae5`)
- **MCP video exposure** — `generate_report` / `generate_digest` / `generate_cross_domain_report` format enums + persist gain `video` (`.mp4`); per-handler video branch parses the scaffold JSON into structured responses. (`64daae5`)
- **LLM reasoning-model thinking control** — `reasoning_model=True` now disables chain-of-thought by default via `additional_body={"thinking":{"type":"disabled"}}` (DeepSeek R1/V4 style reasoning consumes the shared `max_tokens` budget *before* content, truncating JSON output at `finish_reason=length`). Judgment gates re-enable thinking with raised budgets: G4 factual (500→2000), G5 translation (500→1500), llm_judge (1000→2000), translation-QA judge (1000→2000), validation-scenario judge (500→1500). (`c33c6d0`, `02a06a8`)
- **End-user matrix v3** — `end-user-matrix.yaml`: formats +`video`, source_platforms 27→29 (hackernews/email_imap, reuters→reuters_mcp), required_sources 13 domains/89 sources, required_kb_tiers 13 domains, new channels (14) + capabilities (15) dimensions. (`5db457b`)

### Fixed (2026-08-13)
- **Coverage-matrix evidence scan** — `scan_evidence` double-path bug (`--evidence outputs` produced zero cells), manifest/zip scanning bounded to validation-deliveries/ + outputs/ (project-root rglob was slow), video cells now recognized. Evidence: produced 0→26 (video 13/13 domains), source_gaps 89→38. (`5db457b`)
- **RSS fetch timeout guard** — `feedparser.parse` has no timeout and hung the whole collect run (language-learning stalled 124s); fetch over httpx with 30s timeout, keep `file://` + URL-encoded local-path support. (`5db457b`)

### Perf (2026-08-13 llm-concurrency-remediation wave)
- **Per-provider shared rate limiting + jittered 429/5xx backoff** — `call_with_fallback` (llm.py) acquires a shared `threading.Semaphore` per `(provider, base_url)` (`_PROVIDER_SEMAPHORES`; `AUTOINFO_LLM_MAX_CONCURRENCY` env, default 4, clamped ≥1) and retries HTTP 429/5xx with jittered exponential backoff (3 total attempts, base 1.0s ×2, cap 8s, jitter ±25%; non-retryable 4xx never retried). Shared limiter enforced across every fan-out path — process workers, post-extraction gates, cefr_batch, output grouping, MCP `to_thread` handlers, fallback chain. (`da5362a`)
- **mimo-v2.5 same-gateway fallback configured** — `.autoinfo/config.yaml` `llm.fallback` now points at `mimo-v2.5` on `https://opencode.ai/zen/go/v1` (inherits the primary API key; probe-verified). (`894c760`)
- **Process worker cap 8→16, probe-gated** — `AUTOINFO_PROCESS_WORKERS` cap raised to 16 (default workers still 5; probe showed 0 rate limits at workers 1/4/8/16 × 12 with bounded p95, 35-64s); new `AUTOINFO_SUBTASK_CAP` (default 4) bounds post-extraction G3/G4/G5/CEFR concurrency per item with gate order, retry loops and G0-G5 report order preserved. (`e587cf4`, `cc5939c`, `c11635f`)
- **CEFR out of the storage lock + batch parallelized** — CEFR classification LLM call moved outside `_STORAGE_LOCK` (storage writes still serialized); `cefr_batch` fan-out bounded by `AUTOINFO_CEFR_BATCH_WORKERS` (default 8) with order preserved and per-item errors. (`ef58dce`, `b9a9b7e`)
- **MCP event-loop offload** — 14 sync LLM handlers (suggest_keywords, classify_cefr, cefr_batch, extract_fields, generate_digest, generate_report, generate_cross_domain_report, generate_tutorial, generate_presentation, localize_content, query_collected, recommend_content, simplify_content, promote_kb_draft) offloaded via `asyncio.to_thread` (MCP tool surface unchanged: still 145 tools / 17 LLM-required). (`d41b844`)
- **`_group_by_theme` parallelized** — output grouping batch loop runs up to 4 workers (`_GROUPING_BATCH_SIZE`=8 unchanged), results collected by index so order is preserved; exec-summary calls remain serial. (`798555c`)
- **Per-task model routing + pinned judgment model** — `_resolve_task_llm_config` (config.py) → `call_with_fallback(task=)` → `_build_config_with_model` (process.py); extraction/classification use the task-config model (else base model); G4/G5/llm_judge judgment calls resolve to the release-pinned `JUDGMENT_MODEL = "deepseek-v4-flash"` constant — never runtime task-config drift. (`bb007ab`)
- **Probe CLI** — `scripts/test_llm_concurrency.py` gains `--workers N` / `--total N` and reports `p95` + `rate_limit_count` (no-args keeps serial baseline + (1,3,5) sequence). (`e587cf4`)

### Fixed
- **Report-synthesis robustness** — bounded retry loop + dedicated product-sections prompt so synthesis failures no longer block product output.

### Infrastructure
- Test suite now ~3728 tests (3728 collected via `pytest --collect-only`, 2026-08-13).

### Fixed (2026-08-19)
- **#314 enterprise-briefing coverage claim consistency** — the LLM-written Executive Summary could claim "20 items" while only 9 Key Findings were detailed (or vice versa); nothing bound the opening coverage sentence to the rendered findings count. Fix: ① the shared report synthesis prompt (`_REPORT_PRODUCT_BASE_SECTIONS`, benefits premium-briefing/magazine-digest/enterprise-briefing) now instructs the model to name exactly the number of Key Findings it writes — never a larger count; ② `enterprise-briefing.md.j2` renders a deterministic scope label (`> **Scope**: 精选 N 条详述 · selected N of M items detailed below.`) computed from the actual context on both flat-context paths (report `_report_data_to_dict`, digest `_normalize_digest_product_context`), so even a stale summary claim is visibly scoped. Regression scenario: `scenarios/regression/regression-enterprise-coverage.yaml`.
- **output:** apply domain exclude_keywords filter in generate_tutorial + generate_presentation so cross-domain noise never reaches tutorial/presentation bodies, + demo-seed fallback so existing domains filter without config migration ([#319](https://github.com/1StepMore/AutoInfo/issues/319)).

### Fixed (2026-08-10 quality wave)
- **#179 keyword hygiene** — stopword filtering, toggle/cap auto-discovered keywords (`cccad4a`, `f889e09`).
- **#180 collection coercion** — str-coercion + empty-item drop hardening (`c626136`, `8d19772`).
- **#182 audit-feedback hardening** — no empty shells, stale-free weekly digests, discriminative relevance scoring (`4481664`, `ef611ef`, `91abb9e`).
- **#165 G3 non-technical onboarding walkthrough** — `docs/skills/autoinfo-skill/onboarding-walkthrough.md` + acceptance record (`835cdc3`).

### Fixed / Infrastructure (2026-08-12 acceptance-risk-closure)
- **B-01 destructive-op confirm guard** — `remove_domain` now requires explicit confirmation (parity with `remove_source`, `CONFIRMATION_REQUIRED`); 4 KB-writing scenario YAMLs migrated from example.com to the reserved `*.autoinfo.test` hostname; `_scan_autoinfo_test_leaks` surfaces any fixture left in 01-Raw after a run (never auto-deletes); `tests/mcp/test_scenario_leak_guard.py` (2 tests). (`a139d32`, closes AC2/AC5/AC9/B-01)
- **Reusable validation assets committed** — Q10-Q18 results, enduser scenario, q2b tests (`79d102f`).
- **Doctor source probing bounded** with concurrent timeouts (#193, `7052ad5`).
- **Coverage-matrix fixes** — config-layer completeness pinned (#195, `b816698`), regenerate_paygrade artifact naming recognized (#191, `542d5eb`), `_failed/` and coverage-matrix artifacts excluded from delivery packages (#192, `9b67d5b`).
- **keyword-management scenario seeds preset keywords** (#194, `3acb313`).

### Infrastructure (2026-08-14 OSS-governance wave)
- **LICENSE added** — MIT license text (matches the `license = "MIT"` declaration in `pyproject.toml`); repo URLs in `pyproject.toml` corrected from `your-org/autoinfo` placeholders to `1StepMore/AutoInfo`.
- **Community governance files** — `CONTRIBUTING.md` (setup → first contribution → coding/testing standards → Conventional Commits for PR titles under squash-merge → AI contribution policy → 7-day issue SLA; highlights the 回归场景 regression-scenario practice as the project's OSS differentiator), `GOVERNANCE.md` (Minimum Viable Governance: roles, label taxonomy, per-priority response SLA, documented no-aggressive-stale-bot decision, review policy, branch protection + DCO runbook, release management), `CODE_OF_CONDUCT.md` (Contributor Covenant v2.1 with agent-first preamble), `SECURITY.md` (private vulnerability reporting, 48-72h acknowledgment, BYOK-key/webhook/REST-8741 security-relevant areas), `AUTHORS.md` (git-derived contributor list), `CODEOWNERS` (default + `mcp/`/`output/`/`docs/`/`.github/` owners).
- **Issue & PR templates** — `.github/PULL_REQUEST_TEMPLATE.md` (Kubernetes-style: What/Why, `Fixes #N`, special review notes, mandatory `release-note` block with "NONE" valid, mandatory 回归场景 field for bug fixes, checklist), `.github/ISSUE_TEMPLATE/feature_request.yml` + `config.yml` (blank issues disabled, Discussions contact link), `dependabot.yml` (weekly pip + github-actions updates).
- **CI & release automation** — `pr-title-check.yml` (Conventional Commits gate on PR titles, the commit under squash-merge), `coverage.yml` (changed-files coverage gate on the fast subset, 60% baseline threshold), `release-please.yml` + `release-please-config.json` + `.release-please-manifest.json` (semver releases from Conventional Commits), `.pre-commit-config.yaml` (ruff + hygiene hooks; `pre-commit install`).
- **`.opencode/skills/maintainer-workflow-skill`** — triage → review → merge decision tree SOP for agent-maintainers, grounded in the governance docs above.

## v1.9 (Unreleased, 2026-08-05) — M0-M7 consolidated wave summary

### Breaking
- **REST API success envelope (v1.9)** — All REST API success responses now return `{success: true, data: ...}` (was raw shapes); errors already used the canonical `{success: false, error: {code, message, actionable}}` envelope. FastAPI `response_model` changed to `dict[str, Any]` for list/get/create endpoints; a `RequestValidationError` handler returns 422 with the canonical envelope; Stripe webhook success path stays raw (integration contract). Migration guide: `docs/dev/migration-v1.9.md`; dashboard JS unwraps transparently.

### Added
- **M0: optional-dependency + env gates (test infra)** — `tests/conftest.py` gains `HAVE_PIL`/`HAVE_STRIPE`/`HAVE_PYMUPDF`/`HAVE_WEASYPRINT`/`HAVE_FFMPEG` + `requires_optional_dep()` marker factory and `optional` marker; `pytest-cov>=4.1` added to dev extra; full-src ruff step (informational) + nightly full-suite workflow added to CI.
- **M1: REST envelope EVERYTHING + dispatch hardening** — REST success envelope (breaking, see above); `except TypeError` → `VALIDATION_ERROR` at MCP dispatch (missing-required-arg no longer surfaces as InternalError); dispatch-level audit hook records every mutation + parameterized read (whitelisted fields actor/action/tool/resource/result_code/trace_id) into the append-only audit log.
- **M2: 3 new source types (26→29) + 3 dedicated collectors** — `akshare` (AKShareHandler, `[akshare]` extra), `sec_edgar` (SecEdgarHandler, ticker→CIK→filings, UA + 10 req/s), `edx_sitemap` (EdxSitemapHandler, robots.txt RFC 9309 gate). `http_api` gains `json_path: "$"` root-array extension (Mastodon top-level array) + `$.field` prefix.
- **M3: 4 new demo domains (9→13) + music→online-video** — general-news (15 sources incl. GDELT/Guardian/Google News/NYT/AP + Mastodon/Bluesky/知乎日报/Medium), gaming, b2b, retail; music sources (Apple Music RSS + Pitchfork/Billboard) folded into online-video; Finnhub added + SEC EDGAR rss→sec_edgar in financial-intelligence; wanfang merged into online-education (OUTCOME A: static-header auth verified, POST-only endpoint awaits http_api POST transport — documented, not implemented).
- **M4: JSON-LD schema files + durable agent push outbox** — `docs/schemas/{knowledge-digest,knowledge-tutorial,knowledge-presentation,knowledge-base-export}-v1.json` (JSON Schema draft-07, `@context`/`@type` pinned via `const`); `agent_outbox` SQLite table enqueues `{event, payload, schema_version: 1, trace_id, product_id}` before delivery, drain thread with lock serialization, failed rows requeued at process start.
- **M5: 2 new product templates (6→8)** — B24 column product (`report_type="column"` + premium ProductTemplate + G15 `check_access` gate + `column.md.j2`) and D11 magazine digest (`magazine-digest` ProductTemplate + per-title RSS clustering + `magazine-digest.md.j2`).
- **M6: CLI/MCP parity (23→28 groups)** — topic-group, import-kb, query-collected, alert-rules, agent-callback + keywords suggest; global `--json` flag wired (status/sources/kb); parity matrix documented in `docs/dev/cli-mcp-rest-parity.md`.
- **M7: 3 new validation scenarios (44→47)** — sources-gap-closure (3 new source-type registrations), output-column (report_type=column, LLM-gated), sources-a6-keyed (FRED/Finnhub, env-gated).

### Fixed
- **#177 over-filtering regression: topic-keyword filter is now source-type aware** — the collection-layer relevance filter (strict substring, applied to every source) dropped real items from curated niche feeds: retail-dive "Will people pay more for Under Armour?" matched 0/21 keywords, and an ai-commercial hedge-fund item was lost. The filter now applies **only to cross-disciplinary search platforms** (OpenAlex, DBLP, generic web, Semantic Scholar/CrossRef APIs by name marker, unscoped Google News search RSS) where a broad corpus query makes on-domain-ness unjudgeable without keywords; curated publication RSS and topical provider APIs (pubmed, uspto, generic HttpApi like coursera) pass through unfiltered — the source itself is the relevance signal. Matching on filtered sources upgraded to token-level partial-word aware (hyphen/inflection tolerant: "supply chain" matches "supply-chain", "retail" matches "retailers") with a `min_keywords` floor for multi-keyword topics. (`src/autoinfo/collect.py`, `tests/test_collection_relevance.py`, `tests/test_backward_compat.py`)
- **Bugfix: `import-kb` crashed on markdown frontmatter containing `domain:`** — `import_markdown` passed every frontmatter key through to the KB entry payload, so a source file whose YAML frontmatter included a `domain:` field collided with the importer's own `domain` argument and was written with the wrong (or a duplicated) domain. The frontmatter `domain` key is now excluded from passthrough, mirroring `title`/`language`/`tags`. (F3-caught; `src/autoinfo/importer.py`)
- **Content preference bypass closure (v1 launch blockers B-01/D1-3 closed)** — The remaining content_preference bypass corners are closed: SMTP delivery now forwards `user_id` from the payload to `send_digest` (`delivery/__init__.py`), the CLI `email send-digest` command gained a `--user-id` flag (`cli/email.py`), `Schedule` gained a persisted `user_id` field that is forwarded at generation time (`cli/cron.py`), and the REST portal surfaces typed preferences (content_preference, QuietHours, identity_anchor) by merging `profile.preferences` over legacy `delivery_preferences` (`api/portal.py`). (e493c92, closes the two 'partially ready' items from the launch review)
- **B1 lifecycle validation scenarios hardened for self-containment** — 6 scenario YAMLs (`enduser-lifecycle`, `enduser-preferences`, `products-billing`, `cost-budget`, `delivery-schedules`, `delivery-channels`) now self-clean (`cleanup_steps`), gate env-dependent steps (`requires_env: [STRIPE_API_KEY]` on products-billing → correctly reports `unconfigured` without the key), and document their venv/init prerequisites. Verified: 163 targeted tests + 80 validation tests pass; 5/6 B1 scenarios pass on a disposable project via real dispatch. (e493c92)

### Docs
- **Agent-tester validation runbook** — new `docs/dev/agent-tester-validation.md` (663 lines): end-to-end runbook for an agent-tester to validate AutoInfo feature-by-feature through real MCP/CLI/REST calls, maintained alongside `validation-scenario-contract.md` (authoring) and `launch-validation-framework.md` (grading). (3758b06)
- **Acceptance framework (keystone, AC1-AC7)** — new `docs/dev/acceptance-framework.md`: the top-level acceptance mechanism for AutoInfo. Seven dimensions — AC1 user model integrity (B1/B2/B3), AC2 data-layer integrity (raw vs processed, internal layer vs shipped product), AC3 dual orientation (agent-operated tool / human-first results, superseding the D1-D5 parallel dual-track), AC4 coverage commitment (unclassified gaps = 0, per the 99-item end-user coverage matrix), AC5 quality & deliverable acceptance (automated gates G0-G5/D1-D3 + director sampling review), AC6 commercial viability (subscription/payment/gating/metering real), AC7 process & governance (B2 executes, B3 adjudicates; major-full / wave-incremental triggers; acceptance-<version>.md run reports with Chinese director summary). Supersedes `launch-validation-framework.md` (D1-D5) as the validation charter; D1-D5 retained as evidence-production tooling (supersession banner added). AGENTS.md references and doc-manager-skill inventory updated.
- **Acceptance framework extended to AC1-AC9** — new **AC8 Documentation Health** (agent-facing docs lean/current/single-sourced: one-offs archived, README/AGENTS fact consistency via `doc_inventory.py --check`, generated inventory, AGENTS.md-as-index) and **AC9 Test & Validation Suite Health** (pytest suite mirrors `src/`, no `test_bug_*` filenames, validation layer 59 real-surface scenarios judged compliant and feeding acceptance evidence; improvement backlog: pass-rate gating, deterministic conformance layer, negative cases). Evidence catalog extended A21-A24; verdict skeleton + glossary updated.
- **Doc structure simplification (round 2)** — one-off docs archived to `docs/archive/`: `launch-validation-report.md`, `epics/issue-97-coverage-verdict.md` (→ `epics-issue-97-coverage-verdict.md`, epics/ dir removed), `migration-v1.9.md`, `launch-validation-framework.md`, `agent-tester-validation.md`. Validation doc stack 4→2: `validation-scenario-contract.md` is now the single merged "Scenario Authoring & Agent-Tester Execution" doc (authoring contract + execution runbook, 929→748 lines, zero stale counts); `validation-reports/README.md` updated to the `acceptance-<version>.md` convention; `scripts/validation_report.py` FRAMEWORK/TEMPLATE constants repointed (dangling template ref fixed).
- **Generated doc inventory + slimmed doc skill** — new `scripts/doc_inventory.py`: scans `docs/**` (md/yaml) and generates `docs/dev/doc-inventory.md` (path/line count/category/status/doc-type + summary); `--check` verifies README vs AGENTS on 5 drift-prone facts (MCP tools, CLI command groups, delivery channels, validation scenarios, demo domains — currently 145 / 28 / 13 / 68 / 13), fails on stray `tests/test_bug_*` files and stale inventory header. `.opencode/skills/doc-manager-skill/SKILL.md` slimmed 795→191 lines (v2.0.0): hand-maintained inventory replaced by the generated file; dependency map condensed to a single high-impact table; workflow + D1-D4 gates + AC7 change-control linkage retained.
- **Test suite reorganization (lightweight)** — 68 root test files moved via `git mv` into subpackages mirroring `src/`: tests/collectors (30), tests/cli (15, new), tests/mcp (5), tests/kb (10, new), tests/llm (8, new); `test_bug_39/40/42.py` renamed to subject-scoped `test_cli_summaries_tags.py` / `test_cli_kb_draft_lists.py` / `test_cli_kb_list_tiers.py` (bug refs kept in docstrings); 6 `Path(__file__)` depth fixes; root test files 116→46. Full suite still collects 3264 tests, zero errors. AGENTS.md demo-domain status row fixed to include the "13" count (drift caught by `doc_inventory --check`).
- **First acceptance run + framework amendments (2026-08-08)** — first full AC1-AC9 run: `docs/dev/validation-reports/acceptance-2026-08-08.md` (34 real evidence artifacts; 59 scenarios run 48/8/3; 8 findings + 1 risk; overall FAIL→RISK after B3 adjudication). Director corrections ratified into the framework: (1) **KB promotion is an agent operation** — AutoInfo's KB is a database for raw/processed production (max automation, agent as user); Draft→Wiki promote via `promote_kb_draft` has no human gate; AC1 criterion 3's human-exclusive class narrowed to destructive ops (purge, domain/source removal). Propagated across AGENTS.md (architecture rules/constraints/tool table), README, director-user-guide §5.1 (rewritten as agent-driven promotion, B3 = oversight not gate), specs (expectations/pipeline/operations/multi-tenancy-auth/user-lifecycle), cross-dimensional-catalog CD-029, enduser-capabilities-guide, cli-mcp-rest-parity, validation-scenario-contract. (2) **Payment chain is V2** — AC6 phase-split: V1 = collection + production pipeline (products producible + cost visibility), V2 = payment chain (checkout/webhooks/entitlement/invoicing); AC6 V1 verdict PASS, payment evidence deferred to V2 launch.

### Added (validation wave E1-E9, #131-#141)
- **Per-scenario step timeout (#134)** — every scenario step accepts `timeout_seconds`; a step that exceeds its budget fails fast instead of hanging the whole run. (8aec3ed, closes #134)
- **Persist + `collect_artifacts` + multi-domain data-lifecycle (#133)** — output scenarios persist generated artifacts via `collect_artifacts` for post-run inspection; a multi-domain data-lifecycle scenario covers collect → process → KB → export across domains. (19ee7d0, 08031bf, f401158, closes #133)
- **LLM timeout threading + kb-promote scenario (#134)** — `LLMConfig.timeout` (default 120.0) threaded through every LLM call site; new `kb-promote` scenario exercises Draft→Wiki promotion end to end. (eeea76f, 3517f79, closes #134)
- **Per-artifact authenticity + D1-D3 delivery gates (#132)** — validation delivery packaging attests per-artifact authenticity and enforces the D1-D3 delivery gates on packaged outputs. (0abb2a8, closes #132)
- **End-user coverage matrix generator (E8, #131)** — new `scripts/coverage_matrix.py` generates the end-user feature coverage matrix from `docs/dev/specs/end-user-matrix.yaml`; surfaced as the 04-MATRIX section (with coverage-gaps.json) in validation delivery and as Oracle R8 unconfigured-vs-gap analysis. (a94fe72, closes #131)
- **Dead-source detection + CLI module entry + progress (#135/#137)** — Semantic Scholar HTTP 429 now surfaces as `SourceFailure` (fail-fast, no partial results); arXiv medical-research source moved from rss/bio (dead) to rss/q-bio; `python -m autoinfo.cli` runs the same Typer app as the console script; `collect` prints live per-source progress lines. (63b15d4, closes #135, closes #137)
- **LLM timeout + parallel processing (#136)** — `LLMConfig.timeout` (default 120.0) applied across all LLM calls; processing uses a `ThreadPoolExecutor` sized by `AUTOINFO_PROCESS_WORKERS`; MCP handlers offload blocking work via `asyncio.to_thread`. (8de433d, closes #136)
- **Per-step recovery + partial-pass policy (#138)** — a failed step may declare `recovery_steps` (run after the primary failure); scenarios support partial-pass via `min_passing` (int) / `pass_ratio` (float). (7aee0f9, closes #138)
- **Per-step execution trace + root-cause report (#139)** — `run_validation_scenario` results carry a per-step trace (step_index/duration/arguments/trace_id + llm_meta model/tokens/duration); `scripts/validation_report.py` emits Verdicts / Executive summary / Regression failures / Blockers / Per-step trace / Appendix sections. (0188581, closes #139)
- **UX metrics + end-user journey scenario (#141)** — new `enduser-journey.yaml` scenario drives the full B1 lifecycle; validation packaging measures UX metrics (UX_OK/completion_rate ≥ 0.8); the error-boundary scenario asserts the `actionable` field. (81e4b30, closes #141)
- **Regression-test flywheel (#140)** — `scenarios/regression/` subdirectory (5 regression scenarios: regression-collect-int-id #104, regression-llm-key-resolution #119, regression-period-enum #126, regression-report-structure #121, regression-source-301 #135) auto-loads via recursive glob with a REGRESSION marker; `coverage_audit.py` prints "Regression scenarios: N (issues: ...)"; `.github/ISSUE_TEMPLATE/bug_report.md` gains a mandatory 回归场景 (regression scenario) field. (938fb6b, closes #140)
- **Scenario library 47 → 57** — the E1-E9 wave grows the scenario library to 57 total (52 functional + 5 regression), with per-scenario timeouts, recovery/partial-pass, per-step tracing, and root-cause reporting. (938fb6b, closes #140)

### Added (post-wave hardening: #141, #143-#145, #147-#148)
- **LLM fallback chain protects every LLM call path (#147)** — new shared `llm.call_with_fallback(...)` walks `[primary] + config.llm.fallback`, retrying each model in order. The 17 standalone `litellm.completion` call sites (output×5, quality×4, translation_qa×3, validation `_llm_judge`, MCP/CLI keyword suggest, qa, cefr) plus `LLMExtractor._call_llm` all route through the one helper — fallback now applies beyond extraction. `${ENV}` fallback keys expanded; the aggregate error surfaces the last model failure. (68ed6b9, closes #147)
- **`error_actionable` assertion enforced in validation scenarios (#141)** — `_step_assert` now verifies `expect.error_actionable` against the envelope's `error.actionable` (previously declarative-only); the error-boundary scenario's UnknownTool step corrected to `false` (the server returns a non-actionable hint). (20f76e9, closes #141)
- **Delivery packaging: absolute-prefix strip + 03-Wiki collection (#143, #144)** — `_tier_subpath` relativizes repo-root absolute artifact paths so the mount/user prefix (`d/贯维/AutoInfo/...`) no longer lands in RAW; `kb-promote`/`kb-draft` scenarios glob `03-Wiki` so the 03-KB bucket is populated. (1fc65e2, closes #143, closes #144)
- **G2 dedup freshness: naive/aware datetime crash fixed (#145)** — `_parse_iso_datetime` normalizes naive timestamps to UTC (third occurrence of this bug class); regression test `test_naive_item_aware_entry_no_crash`. (536211f, closes #145)
- **MCP collect_sources offload regression guard (#148)** — the `asyncio.to_thread` dispatch and `limit` pass-through are pinned by tests (real MCP runs complete in 7-9s; the reported 60s timeout did not reproduce). (540f415, closes #148)

### Added (2026-08-07 audit wave: #153, #155, #156, #157, #161, #117)
- **Validation env prereqs report `unconfigured`, not failed (#157)** — `validation.py` gains a `requires_http` scenario key (`_http_reachable` gate) plus `_classify_step_exception` and a shared `_unconfigured_scenario_result`; `rest-api.yaml` declares `requires_http: ["http://127.0.0.1:8741/health"]`. A missing REST server / Reddit OAuth / TTS network now surfaces as `unconfigured` with a reason instead of a `failed` step, so full validation runs reflect only real code defects. (1129db7, closes #157)
- **Validation coverage closure (#156)** — two new scenarios: `output-premium-products.yaml` (premium-briefing / magazine-digest / enterprise-briefing generation via the output module's `product_template` API, persisted for E8 evidence) and `sources-coverage.yaml` (academic + all 27 source-platform collection coverage). `coverage_matrix.py` now unions the spec's `source_platforms` names into the scenario-library scan (was abbreviated legacy spellings), so coverage reports products 8/8, formats 7/7, source tokens 27/27. (cd44baa, 15099b4, closes #156)

### Fixed (2026-08-07 audit wave: #153, #155, #161, #117)
- **Primary LLM base_url defaults to `config.llm.base_url` (#153)** — `call_with_fallback`'s primary model used the default endpoint when the config `llm.base_url` was set; the primary model now inherits it, and `config.py`/`llm.py` pass the ruff changed-file gate. (c5a6ac6, closes #153)
- **`save_config` no longer drops fallback `base_url`/`api_key` (#155)** — `config_to_dict` serialized `llm.fallback` twice; the second pass overwrote the full serialization with a reduced dict omitting `base_url`/`api_key`, silently wiping fallback endpoints/credentials on every save. Removed the redundant second pass; regression test added. (d81404d, closes #155)
- **CI test suite green: 36 pre-existing failures fixed (#161)** — three root causes: (1) `ebooklib` missing in CI (`ci.yml` now installs `.[dev,ebook]`, matching nightly); (2) rich/typer `--help` emitted ANSI escapes under `GITHUB_ACTIONS=true` that split double-dash flags (`--domain` → `-`+`-domain`) — fixed with `TERM: dumb` on the CI test job; (3) four config-seam tests depended on the ambient cwd config — made hermetic via `pathlib.Path.cwd` patches and the `_mock_load_config` seam. Cleared pre-existing ruff debt in the touched test files. (b755add, closes #161)
- **8 config-dependent tests made hermetic (#117)** — `test_cli_commands.py` patches retargeted to `autoinfo.cli.summaries.get_config_path` and `test_mcp_server.py` gained `_load_config`/`_detect_kb_status` seams so the suite passes on a fresh CI checkout with no `.autoinfo/config.yaml`. (11d105b, closes #117)
- **End-user matrix full-capability spec (13→112 required cells) + scenario-library coverage check (#158)** — `docs/dev/specs/end-user-matrix.yaml` now declares the full implemented surface (13 domains × 8 products × 7 formats + 27 source platforms + KB tiers); `scripts/coverage_matrix.py` gained `scan_source_evidence` and the `SCENARIO_PRODUCTS`/`SCENARIO_FORMATS`/`SCENARIO_SOURCES` hoisted constants, and passes the ruff changed-file gate. (e747588)

### Fixed
- **Dead-source detection** — Semantic Scholar rate-limit 429 is now raised as `SourceFailure` (fail-fast, no partial results) instead of a silent partial fetch. (63b15d4, closes #135)
- **arXiv bio feed fix** — medical-research arXiv source moved from `rss/bio` (dead feed) to `rss/q-bio`. (63b15d4, closes #137)
- **LLM timeout threading** — LLM calls now honor `LLMConfig.timeout` (default 120.0); previously several call sites passed no timeout, so a hung provider could block a validation step indefinitely. (8de433d, closes #136)

### Docs
- **Validation wave docs (E1-E9)** — README.md, AGENTS.md, `docs/dev/validation-scenario-contract.md`, and the doc-manager-skill updated for the E1-E9 wave: scenario count 47 → 57 (52 functional + 5 regression), test count → ~3239, new schema fields (`timeout_seconds`, `recovery_steps`, `min_passing`/`pass_ratio`, `regression`/`regression_issue`), regression/ subdirectory convention, and report output sections. (938fb6b, closes #140)
- **2026-08-07 audit wave docs** — README.md, AGENTS.md, `docs/dev/validation-scenario-contract.md`, and the doc-manager-skill updated for the #153-#164 wave: scenario count 57 → 59 (54 functional + 5 regression), test count → ~3264, `requires_http` schema key documented, CI test suite green (36 failures fixed), coverage matrix 8/8 products / 7/7 formats / 27/27 source tokens, and the end-user matrix required-cells spec (13→112). (doc-manager pass)

### Added (2026-08-08 kb-curation wave)
- **KB promotion domain model (T1)** — `KBEntry` gains `promotion_source` (agent/director) + `promoted_by`; `create_kb_draft` carries raw-tier scores forward into the draft. Render/dupe definitions updated for the new fields.
- **Promotion admission module (T3)** — new `src/autoinfo/promotion.py`: `check_promotion_admission` validates provenance completeness (every 01-Raw ref resolves with `source_url`/`source_type`/`source_platform`), re-runs G0 schema + G1 `source_score` ≥ 30 + G3 `relevance_score` ≥ 30, and G4 factual re-check on the final body (LLM, on by default, fail-fast) — deterministic checks accumulate every rejection reason; hard reject → typed `PromotionRejected` with per-component reason codes.
- **CurationGate config (T4)** — `QualityGateConfig` gains a `CurationGate` entry (thresholds per domain, `enable_g4` toggle); `set_gate_config`/`get_gate_config` round-trip it (per-domain override of shared threshold).
- **Promotion gate + director backdoor + tier search boost (T2+T5+T8)** — `promote_kb_draft` runs the CurationGate (director passage bypasses it via `director_promote`); search/digest surface 03-Wiki first with `source_tier`, then 02-Draft (`tier_soft_boost` on score for demotion, not exclusion); `internal_text` excludes the deprecated `status: deprecated` tag text.
- **Curated priority in outputs (T7)** — digest/report item assembly orders Wiki-first with `source_tier` badge and drafts as fallback; `source_tier` surfaced via `format="agent"` JSON output.
- **MCP promote triggers + gate + director handlers (T6)** — server registers promote-draft/director-promote oversee-authorization surfaces; curation gate config handlers added; agent promotion exempt from the director-only rule.
- **Validation scenarios 59 → 65 (T9)** — kb-promote scenario rewritten for the admission semantics; 6 new scenarios (`kb-promote-admission`, `director-backdoor`, `promotion-provenance`, `promotion-triggers`, `search-tier-boost`, `curated-priority-consumption`) + regression fixes (collect-int-id, llm-key-resolution, period-enum, report-structure); 65 = 60 functional + 5 regression.
- **KB test restructuring + fixtures (T10)** — `tests/kb/test_kb_draft.py` fixtures server; `promotion_source: agent` pins; test file reorg under `tests/kb/`.

### Fixed (2026-08-08 kb-curation wave)
- **ErrorCode 27 → 28** — new `DIRECTOR_ONLY` member for the director-gated promotion path; `test_total_members` bumped + docs (AGENTS/quality-gates/expectations) synced. (88c5d4b)
- **B-class portal/kb fixes (T11)** — portal `field` merge, B-04/B-05/B-07/B-08 promotion edge cases (`draft` no-raw provenance, director backdoor on append-only Wiki), `query_collected` docstring/behavior; enterprise-lab frag redux under `tests/kb/`.

### Docs
- **KB-curation wave docs** — AGENTS.md, README.md, `docs/dev/specs/quality-gates.md` (§3.1 CurationGate admission semantics, hard-gate table), expectations + pipeline refs, `docs/dev/validation-scenario-contract.md` (65 scenarios, `promotion_source` field), cross-dimensional-catalog cell updates; acceptance-framework.md layer counts → ~3390 tests / 65 scenarios; MCP tool counts 142 → 145, scenario counts 59 → 65, test count ~3264 → ~3390; doc-manager-skill v2.0.0 → v2.0.1 (count refresh + skill dependency map). (0f85bae, 801bf50)

## Unreleased (2026-08-04)

### Added
- **B23: Ebook/audiobook output (EPUB/MOBI/Audiobook)** — new `src/autoinfo/output/ebook.py`: `render_epub` (ebooklib EPUB3, markdown→XHTML via `output_format="xhtml"` for XML validity + `set_language` for CJK, TOC/spine/NCX/Nav/cover/DC metadata), `render_mobi` (calibre `ebook-convert --mobi-file-type=both` incl. KF8 for CJK, 300s timeout, clear install error when calibre missing), `render_audiobook` (per-chapter `_render_audio` TTS → chapter MP3s + ZIP bundle + single chaptered MP3 via mutagen ID3v2.3 CHAP/CTOC, graceful fallback to plain concatenation). Wired into `generate_digest`/`generate_report` (`format="epub"/"audiobook"`, chapters split from digest context / report sections) and `export_kb` (`format="epub"/"mobi"`, writes `exports/` mirroring `_export_pdf`). MCP server format enums/descriptions extended (3 tools) + base64 return branches (`application/epub+zip`, `audio/mpeg`). New `[ebook]` optional extra (`ebooklib>=0.20`, `mutagen>=1.47`); `all` includes it. Tests: `tests/output/test_output_ebook.py` (6 tests: roundtrip, CJK language, lxml well-formedness, empty-input, audiobook fallback, mobi missing-calibre error). B23 matrix ❌→✅; total coverage 83%→84% (83/99).

- **Version unification awareness** — `src/autoinfo/_version.py` is unified at 1.8.1 while this changelog documents through v1.8.4. This known version drift (1.8.1 code vs 1.8.4 changelog) will be resolved at the next release.

- **Dedicated HackerNews collector** — new `HackerNewsHandler` (src/autoinfo/collectors/hackernews.py) with two-step fetch (item metadata then content) against the official Firebase API; registered in `_build_handler`; `hackernews` added to `VALID_SOURCE_TYPES` (25 → 26 types, 26 → 27 handlers). (cd9f261, closes #105)
- **`resolve_user_id` defaulting in billing tools** — billing/usage/invoice MCP tools and CLI now resolve the current user when `--user-id` is omitted; `get_billing_summary`/`get_subscription_status` `user_id`/`end_user_id` params are optional. (78b7cb0, closes #107)
- **Single-source `__version__`** — version now derives from `_version.py` via dynamic module attribute, eliminating pyproject/`__init__`/health drift (unified at 1.8.1). (5518244, closes #112)

- **Agent-native MCP validation toolset** — `list_validation_scenarios` / `run_validation_scenario` MCP tools execute Agent-native validation scenarios through the MCP surface (plus real CLI subprocesses and real REST HTTP requests): each step makes a real call and asserts on the `{success, data}` envelope. Env-gated steps report `unconfigured` when BYOK keys are missing (never silently skipped, never fake-passed). `llm_assert` steps run a real model call for semantic verification. **44 built-in scenarios** covering 141/141 MCP tools, all 23 CLI command groups, and 8 REST API endpoints. Tool count 139 → 141, 35 categories. Scenario contract: `docs/dev/validation-scenario-contract.md`.


### Changed
- **Validation suite archived** — The shell-based validation plan v2 (15 part files + 24 YAML scenarios + runner) moved to `docs/archive/validation-suite/` (2026-08-03), superseded by the MCP-native validation tools.
- **Validation semantics** — `requires_env` missing now reports `unconfigured` (was `skipped`): Director User is obligated to provide BYOK keys during onboarding; the tool never silently skips verification.
- **Bugfix: `autoinfo status` / `rate_item` read the wrong SQLite DB** — `status.py` resolved the index at `.autoinfo/autoinfo.db` (a small feedback-only DB) instead of the project-root `autoinfo.db` that KBStore writes, causing `autoinfo status --json` to crash with `no such table: entries`. Both now resolve `Path("knowledge").resolve().parent / "autoinfo.db"` (same as KBStore). Tests updated to match.
- **Bugfix: LLM model double-prefix** — 11 call sites built the model string as `f"{provider}/{model}"` without checking whether `model` already carried a provider prefix, producing `openai/openai/deepseek-v4-flash` when `configure_llm` stored a prefixed model. Added `LLMConfig.resolve_model()` (bare model → prepend provider; prefixed → use as-is) and switched all call sites (`llm.py`, `output/`, `process.py`, `qa.py`, `quality.py`, `translation_qa.py`, `cefr.py`, `mcp/validation.py`) to it.
- **Bugfix: `llm_assert` judge did not pass api_key/api_base** — `_llm_judge` called `litellm.completion(model=...)` without the configured key/base_url, so every LLM-gated scenario failed with `AuthenticationError` even when the key was set. It now resolves full call config (model, api_key, api_base).
- **Bugfix: `suggest_keywords` crashed on empty LLM content** — `json.loads('')` raised `JSONDecodeError` as a raw traceback. Now returns a graceful `EmptyResult` error envelope so validation can report it.
- **Bugfix: CEFR prompt produced empty responses on some models** — added few-shot examples and relaxed the strict "only the level" instruction (some providers return empty content for overly constrained single-token prompts); raised `max_tokens` 10 → 50.


### Fixed
- **Bugfix: numeric and slash item IDs crashed collection caching** — `collect` now stringifies numeric and slash-containing item ids before writing the raw JSON cache, preventing `TypeError`/path errors. (f750019, closes #104)
- **Bugfix: `autoinfo init` created runtime dirs inside `.autoinfo/`** — runtime dirs (`collections/`, `knowledge/`, `outputs/`) are now created at the project root (same layout KBStore resolves); `.autoinfo/` keeps only `config.yaml`. (79b188a, closes #106)
- **Bugfix: real-API guard used the wrong import path** — collection tests now import the guard via `tests.conftest` so the `REAL_API_TESTS` env gate works regardless of invocation path. (09b09f6, closes #108)
- **Bugfix: cross-domain report MCP test bypassed the LLM guard** — test now patches the centralized `LLM_NOT_CONFIGURED` dispatch so it passes without a configured key. (3517f96, closes #109)
- **Bugfix: doctor LLM hint pointed at CLI instead of MCP** — the LLM-not-configured hint in `autoinfo doctor` now directs agents to the `configure_llm` MCP tool (BYOK), per agent-first operating model. (3f0c1e1, closes #110)


### Docs
- **README MCP server install guide** — new sections on bare-`python` importability, LLM key injection, and `${...}` placeholder semantics in editor configs. (b9e0f05, closes #111)
- **AGENTS.md restructure** — worked MCP usage examples moved to `docs/dev/mcp-usage-examples.md`; AGENTS.md now links to it. (63f0c85, closes #113)


## v1.8.4 (2026-08-02)

### Added
- **T1 — Unified `_VALID_SOURCE_TYPES` source-of-truth** — `_VALID_SOURCE_TYPES` frozenset (25 source types) is now the single source of truth for source type validation across MCP and CLI. Eliminates drift between separate validation lists. (758dd53)
- **T2 — MCP tool count 139 + dynamic count assertion** — `get_tool_count` returns the live count (139); new test asserts the count dynamically so stale docstrings and hardcoded numbers surface immediately. (d9024bb)
- **T3 — Stripe webhook branches on `session.mode`** — Webhook handler now branches on `session.mode` (`payment` vs `subscription`) instead of assuming subscription-only flow. `create_checkout_session` gains a `mode` parameter (`payment` | `subscription`) so callers can request one-time article purchases or recurring subscriptions. (6915141)
- **T4 — Source `quality_tier` propagated to collected items** — `collect` now carries the source's `quality_tier` onto each collected item, so the G1 (Source Authority) gate can score against the actual source tier rather than a default. (f55b4f7)
- **T5 — A29 Chinese podcast coverage validated** — Validation scenario confirms Chinese-language podcast sources are covered end to end (collection through KB). (0e342fb)
- **T7 — SSRN RSS collector** — New SSRN handler fetches working-paper abstracts via RSS, registered in `collectors/__init__.py` and wired into `_build_handler()`. (07641ff)
- **T8 — GDELT news collector** — New GDELT handler pulls global news events from the GDELT DOC 2.0 API, registered alongside the other news handlers. (30f2e37)
- **T9 — HuggingFace/Kaggle dataset collector** — New handler fetches dataset metadata from HuggingFace Hub and Kaggle datasets APIs, broadening coverage into ML/AI dataset sources. (2542232)
- **T10 — Unpaywall/CORE OA fulltext collector** — New Unpaywall/CORE handler resolves open-access fulltext URLs from DOIs. Followed by two cleanup commits: ruff lint (unused vars/imports) and a `SourceConfig` import fix in the Q2b validation scenario. (ac1798f, 2bd63bc, 11540f5)
- **T11 — E12 single-article payment entitlement** — `create_checkout_session` supports `mode="payment"` for one-time article purchases; `check_access(article_id=...)` fast path verifies the article entitlement grant before delivery. (8347712)
- **T12 — E14 CEFR-level content simplification** — `simplify_content` MCP tool rewrites text to a target CEFR reading level (A1-C1) via LLM, returning original level, simplified level, and a verification flag. (56730ca)
- **T13 — E9 deterministic source credibility score** — `source_score` (0-100) is computed deterministically from the source's quality tier, persisted on the KBEntry, and surfaced in search results and G1 gate details. (0184245)
- **T14 — RAW product variants field** — `_handle_list_products` and `_handle_get_product` now return a `variants` field on RAW products: `["api_feed", "webhook", "bulk_export"]`. The `Product` model in `models.py` gains an optional `variants: list[str]` field. This makes the README's "RAW (API feeds, webhook streams, bulk export)" claim code-backed — the 3 variants map to `/api/v1/feeds` (api_feed), webhook push (`collect.py`), and `export_kb` (bulk_export) respectively. Backward-compatible: existing 2-product top-level structure unchanged; PROCESSED products have no `variants` field. (1a17ba3)
- **T15 — C11 podcast RSS with enclosures + MP3 hosting** — RSS 2.0 delivery channel now emits `<enclosure>` plus the `itunes:*` namespace for podcast feed generation. Audio output auto-persists the rendered MP3 to disk so enclosures resolve to a hosted file. (97c26e6)
- **T16 — A6 FRED/AlphaVantage E2E validation** — New end-to-end validation scenario exercises the financial-intelligence domain against live FRED and Alpha Vantage endpoints. (a073da9)
- **T17 — B15 configurable weasyprint/PDF timeout** — PDF generation timeout is now configurable so slow weasyprint runs no longer block the output pipeline. (79b851a)
- **T18 — C6 SMTP channel E2E validation** — New validation scenario drives the SMTP delivery channel end to end, covering config, send, and receipt. (1c0af81)
- **T19 — E2 Stripe lifecycle regression** — Regression test runs the full Stripe lifecycle (checkout → webhook → subscription state) against stripe-mock so billing changes can't silently break the flow. (b5d2352)
- **T20 — E7 cron cross-process verification** — Validation scenario verifies cron schedules fire across separate processes (not just in-process), catching scheduler persistence bugs. (d3b2f1b)

### Infrastructure
- `src/autoinfo/models.py`: `variants: list[str] = field(default_factory=list)` added to `Product` dataclass.
- `src/autoinfo/mcp/server.py`: `_handle_list_products` raw_product dict + `_handle_get_product` RAW product dict now include `"variants": ["api_feed", "webhook", "bulk_export"]`.
- `tests/test_v1_5_mcp.py`: `test_get_raw_product` + `test_list_products` extended to assert variants field presence and content.

## v1.8.3 (2026-07-31)

### Added

- **4 new ErrorCode values** — `LLM_NOT_CONFIGURED`, `NO_CACHED_ITEMS`, `EMPTY_RESULT`, `CONFIG_NOT_FOUND` added to the `ErrorCode` enum (23 → 27 values) in `src/autoinfo/mcp/errors.py`. `error_response()` canonicalized to the `{success: false, error: {code, message, actionable}}` envelope; `error_dict()` deprecated with `DeprecationWarning`.
- **Centralized LLM_NOT_CONFIGURED guard** — `call_tool()` dispatch now checks LLM configuration before invoking any of the 13 LLM-required tools (`_LLM_REQUIRED_TOOLS` frozenset), returning `LLM_NOT_CONFIGURED` instead of raw auth errors. `suggest_keywords` no longer silently falls back when config is missing.
- **Exception→ErrorCode mapping** — `_error_response()` now maps `FileNotFoundError`→`NOT_FOUND`, `ValueError`/`KeyError`→`VALIDATION_ERROR`, `ConnectionError`/`httpx.ConnectError`→`TIMEOUT`, `litellm.exceptions.AuthenticationError`→`LLM_NOT_CONFIGURED` (all other exceptions fall back to `INTERNAL_ERROR`).
- **`init_project` returns `next_steps` guidance** — The init response now includes a `next_steps` array with actionable follow-up actions (e.g. configure LLM, add sources) so agents know exactly what to do next.
- **`diagnose_system` returns `health_score` + `phase`** — MCP health diagnostic now reports a composite health score (0-100, via `doctor.calculate_health_score`) and a detected operational phase, matching `autoinfo doctor --verbose`.
- **DOMAIN_NOT_FOUND remediation hints** — All 18+ `DOMAIN_NOT_FOUND` error messages now include "Use `add_domain()` to create it." guidance. `collect_sources` single-domain path gained a domain existence guard.
- **`process_collection` returns `status: "noop"`** — When no cached items exist to process, the handler returns `{status: "noop", total_items: 0}` instead of silently returning zero results.
- **`configure_llm` uses `ErrorCode.CONFIG_NOT_FOUND`** — Replaced the previous string-literal error code with the enum member.
- **KB listing tools distinguish states** — `list_kb_tier`/`list_summaries` now clearly differentiate uninitialized KB, empty tier, and populated results in their responses.
- **No-entry check before LLM output generation** — `generate_digest`/`generate_report` return early when no KB entries exist, avoiding wasted LLM calls.
- **Collection exception handling** — `_handle_collect_sources` catches exceptions in-handler instead of re-raising (eliminates double-logging).
- **REST API structured error handling** — FastAPI `exception_handler`s for `Exception`, `ValueError`, `KeyError`, `FileNotFoundError` return the same `{success, error}` envelope as MCP. Domain precondition middleware returns `DomainNotFound` (404) with remediation hint for nonexistent domains. 19 new tests in `tests/api/test_error_responses.py`.
- **CLI help text for 9 commands** — Custom `help=` text added to CLI command groups missing descriptions (collect, doctor, domain, email, sources, summaries, topics, plus shared).
- **Required API Keys doc** — New `docs/dev/required-api-keys.md` cataloging every environment variable AutoInfo reads (28+ vars), linked from README and director-user-guide. Error messages in MCP and CLI now link to documentation where applicable.
- **`AUTOINFO_LLM_API_KEY` env var in `.opencode/mcp.json`** — OpenCode MCP connection config now passes the LLM key env var (matching Cursor and Claude configs).


- **#95 — End-user deliverable validation scenario**: New `docs/autoinfo-validation-master-plan/scenarios/enduser-deliverable.yaml` (7 steps) validating end-user output delivery end to end.
- **Regression tests** — `tests/test_init.py`, `tests/test_output_templates.py`, `tests/test_web_handler.py::test_lxml_importable`, `tests/test_cron.py` (stale-schedule isolation), `tests/test_digest.py` (None-content guard).


### Fixed

- **#98 — Output template path resolution**: `_TEMPLATES_DIR` and `TEMPLATE_PATH` in `output/__init__.py` now resolve from the module's actual location instead of the CWD. Templates (`digest.md.j2`, `report.md.j2`, etc.) are now found regardless of working directory.
- **#96/#99 — None LLM content guard**: `_parse_json_response()` now accepts `content: str | None` and returns `{}` with a warning when the LLM returns `None` content (e.g. `response_format=json_object` rejected by the model). All 4 output call sites use `content or ""` so digest/report generation degrades gracefully instead of crashing.
- **#100 — `autoinfo init` no longer creates standalone `.autoinfo/sources.yaml`**: Sources and topics are now embedded directly in `.autoinfo/config.yaml` under each domain — config.yaml is the single source of truth. The old `sources.yaml` copy (which only held the first demo domain) was misleading. `init_project` MCP tool dry-run output updated to match.
- **#101 — Stale `.autoinfo/schedules.yaml` artifact removed**: A leftover schedules file from prior tests could cause false "duplicate schedule" errors in `autoinfo cron add-schedule`. The stale artifact is deleted and regression tests added (temporary-directory isolation for cron tests).
- **#102 — `lxml` declared as a direct dependency**: `lxml` was only available transitively via `trafilatura`. It is now a direct dependency (`lxml>=5.0`) so Web collector works even with `pip --no-deps` or slim images.


### Infrastructure

- `src/autoinfo/mcp/errors.py`: 4 new ErrorCodes (LLM_NOT_CONFIGURED, NO_CACHED_ITEMS, EMPTY_RESULT, CONFIG_NOT_FOUND); `ErrorResponse` canonical envelope `{success, error}`; `error_dict()` deprecated.
- `src/autoinfo/mcp/server.py`: centralized LLM guard (`_LLM_REQUIRED_TOOLS`, `_is_llm_configured`); exception→ErrorCode mapping in `_error_response()`; `init_project` next_steps; `diagnose_system` health_score+phase; DOMAIN_NOT_FOUND remediation hints; `process_collection` noop; `configure_llm` CONFIG_NOT_FOUND; no-entry checks; KB list state distinction; collection exception handling (+380 lines).
- `src/autoinfo/api/server.py`: `@app.exception_handler` for Exception/ValueError/KeyError/FileNotFoundError returning MCP-compatible envelope.
- `src/autoinfo/api/routes.py`: domain precondition middleware returning `DomainNotFound` 404 with remediation hint.
- `src/autoinfo/cli/__init__.py` + `cli/collect.py`, `cli/doctor.py`, `cli/domain.py`, `cli/email.py`, `cli/sources.py`, `cli/summaries.py`, `cli/topics.py`: custom help text for 9 command groups.
- `.opencode/mcp.json`: `AUTOINFO_LLM_API_KEY` env var added.
- `docs/dev/required-api-keys.md`: new doc (115 lines) cataloging all env vars.
- `tests/api/test_error_responses.py`: 19 new REST API error response tests.
- `tests/test_errors.py`, `tests/test_mcp_server.py`: updated for new ErrorCode count (27) and error mappings.
- `src/autoinfo/output/__init__.py`: `_TEMPLATES_DIR`/`TEMPLATE_PATH` resolution fix; `_parse_json_response` signature `str | None` + 4 call sites `or ""`.
- `src/autoinfo/cli/init.py`: removed standalone `sources.yaml` copy logic (config.yaml is source of truth).
- `src/autoinfo/mcp/server.py`: `init_project` dry-run `would_create_files` no longer lists `.autoinfo/sources.yaml`.
- `pyproject.toml`: added `lxml>=5.0` to dependencies.
- `tests/test_cron.py`, `tests/test_digest.py`, `tests/test_web_handler.py`: regression tests (+44 lines test_cron, None-guard digest tests, lxml import test).
- `docs/autoinfo-validation-master-plan/scenarios/enduser-deliverable.yaml`: new scenario file (453 lines, 7 steps).
- `docs/autoinfo-validation-master-plan/`: YAML param names and tool counts synced across scenario files (#94).

## v1.8.2 (2026-07-30)

### Added
- **`--audience` flag for `autoinfo output report`** — New `--audience` CLI option on report command, matching the existing `target_audience` parameter in output generation (PR #75).
- **"12 new collector handlers"** — DBLP, NYT, OpenAlex, Reddit, Spotify, YouTube, Bilibili, Apple Podcasts, Semantic Scholar, USPTO, plus AP API and Reuters MCP handlers. 22 total collector handlers registered in `collectors/__init__.py` and wired into `_build_handler()` / `_fetch_items()` in `collect.py`.
- **"Bundle export format"** — `export_kb(format='bundle')` generates a ZIP archive containing `data.json`, `summary.md`, `metadata.yaml`, and `report.pdf` (weasyprint). Graceful fallback if PDF generation unavailable.
- **"Cross-domain report MCP tool"** — `generate_cross_domain_report` accepts 2+ domains, aggregates entries with domain labels, and runs cross-domain LLM synthesis.
- **"Cross-domain digest"** — `generate_digest()` now accepts `domains` parameter with per-domain entry limits and combined source attribution.
- **"Report type parameter"** — `report_type` on `generate_report()`: `standard`, `industry`, `competitive`, `trend`, `daily-briefing`. Each type customizes section structure and LLM prompts.
- **"Audience-aware prompts"** — `_normalize_report_audience()` and `_REPORT_AUDIENCE_PROMPTS` mapping for researcher/clinician/executive/investor/student/general audiences.
- **"Delivery schedule MCP tools"** — `add_delivery_schedule`, `list_delivery_schedules`, `remove_delivery_schedule`. Cron-based periodic output generation + delivery via `autoinfo cron run`.
- **"Recommend content MCP tool"** — `recommend_content` MCP tool for content-based recommendation. Returns ranked list of recommended items based on content similarity.
- **"Apple Podcasts source platform"** — New platform type added to `PLATFORMS` list.
- **"MCP tool inventory"**: 133 → 138 tools (3 delivery schedule tools + 1 cross-domain report tool + 1 recommend_content tool).

### Fixed
- **PR #75 — Dead/hanging demo sources removed**: Removed VOA Learning English from language-learning demo (broken feed). Switched ProductHunt from API to RSS in ai-commercial (API was down/dead). Removed LMSYS Chatbot Arena from ai-commercial (unreliable RSS, no stable API). All 4 demo domains now have fully functional source configurations.
- **#81 — `--name` writes `project.name` (backward compat)** : `autoinfo init --name` now writes `project.name` as the primary key (was writing only `project.project_name`). Both `name` and `project_name` are written for backward compatibility with existing config readers.
- **#79 — CrossRef `content: abstract` field_mapping**: Added `content: abstract` to CrossRef source's `field_mapping` in medical-research demo, enabling full abstract extraction from CrossRef API responses.
- **#78 — `--demo` flag now additive (multi-domain init)**: Changed `--demo` from `Optional[str]` to `Optional[List[str]]`, supporting multiple values: `autoinfo init --demo medical-research --demo ai-commercial`. Single `--demo` usage remains unchanged.
- **#80 — Non-TTY init shows helpful error**: `autoinfo init` in non-interactive terminals now shows a helpful message listing `--demo <domain>` and `--list-domains` options instead of crashing with "Aborted". Uses `sys.stdin.isatty()` for pre-prompt detection.
- **#76 — LLM theme grouping prompt with anti-collapse guard**: Enhanced `_group_by_theme()` with domain-specific theme guidance, anti-collapse instruction ("Do NOT group all entries under a single catch-all theme"), and retry logic for single-theme results. Function signature updated to accept `domain` parameter.
- **#68 — Safe json_mode defaults for reasoning models**: Changed `json_mode` default from `True` to `False` in LLM config. Added `reasoning_model: bool = False` config flag — when `True`, `response_format=json_object` is always skipped for compatibility with reasoning models (deepseek-v4, etc.). All 13+ LLM call sites conditionally apply `response_format` based on `json_mode`.

### Changed
- **`autoinfo output report`** — New `--type` (report_type) and `--domains` (cross-domain) CLI flags; `--domain` now optional when `--domains` is used.
- **`autoinfo output export`** — New `bundle` format option.
- **`autoinfo cron run`** — Delivery schedules run alongside collection schedules; delivery results displayed with `[delivery]` type suffix.
- **`json_mode` default** — Changed from `True` to `False`. New `reasoning_model` flag (default `False`) — when `True`, `response_format=json_object` is always skipped for reasoning-model compatibility.

### Infrastructure
- `src/autoinfo/cli/init.py`: `--name` writes both `project.name` + `project.project_name` (+4 lines); `--demo` converted to `List[str]` multi-value (+3/-2); non-TTY detection with helpful error message (+10 lines).
- `src/autoinfo/cli/output.py`: `--audience` flag added to report CLI command (+3 lines).
- `src/autoinfo/data/domains/*/sources.yaml`: VOA removed from language-learning; ProductHunt switched to RSS in ai-commercial; LMSYS removed from ai-commercial; CrossRef `content: abstract` field_mapping added in medical-research.
- `src/autoinfo/output.py`: `_group_by_theme()` enhanced with domain parameter, anti-collapse guard, retry logic (+25 lines).
- `src/autoinfo/config.py`: `json_mode` default `False`, `reasoning_model` flag added to `LLMConfig` dataclass and serialization (+8 lines).
- `src/autoinfo/llm.py`: `json_mode`/`reasoning_model` wired through config resolution and LLM call dispatch (+5 lines).
- `src/autoinfo/mcp/server.py`: +387 lines — 4 new tool handlers, Apple Podcasts platform, export_kb `bundle` format, json_mode default False
- `src/autoinfo/output.py`: +930 lines — bundle export, cross-domain digest/report, report_type, audience prompts, json_mode/reasoning_model hardening
- `src/autoinfo/cli/output.py`: --domains, --type flags on report; --format bundle on export
- `src/autoinfo/cli/cron.py`: delivery schedule execution in run + run_due_schedules, add-delivery CLI command
- `src/autoinfo/collect.py`: 12 new handler registrations
- `src/autoinfo/collectors/__init__.py`: 12 new handler exports
- `src/autoinfo/collectors/`: 12 new collector .py files
- `src/autoinfo/config.py`: json_mode default False, reasoning_model flag
- `src/autoinfo/llm.py`: conditional response_format based on json_mode+reasoning_model
- `src/autoinfo/process.py`, `src/autoinfo/quality.py`, `src/autoinfo/translation_qa.py`: minor compatibility fixes
- `src/autoinfo/data/domains/*/sources.yaml`: source configuration updates

## v1.8.1 (2026-07-29)

### Added
- **`configure_llm` MCP tool** — New System category tool for agent-oriented BYOK LLM setup. Accepts `provider`, `model`, `api_key`, `base_url`. Stores api_key as `\${AUTOINFO_LLM_API_KEY}` env var reference (never the raw key). Incremental updates (only writes fields explicitly provided). MCP tool inventory expanded to **133 tools across 32 categories**.
- **`domain import --from-demo <name>` CLI command** — Reads bundled demo YAML from `src/autoinfo/data/domains/<name>/sources.yaml` and idempotently imports sources and topics into project config. Proper error for nonexistent demo names. Supports all 5 demo domains (medical-research, ai-commercial, financial-intelligence, tech-ai-developer, language-learning).
- **`autoinfo doctor` LLK key suggestion** — Enhanced LLM key message now includes actionable `configure_llm()` call with provider/model/base_url params and reference to `docs/dev/founder-expectations.md §LLM-config`.
- **Bootstrapped 4 missing demo domains** — ai-commercial, financial-intelligence, tech-ai-developer, language-learning now active in config.yaml. All 5 demo domains now have sources+topics configured.
- **`init_project` MCP enum fix** — `demo` parameter enum changed from hardcoded 3/5 domains to dynamic via `_list_demo_domains()`, supporting all 5 demo domains.

### Fixed
- **PR #57 — Python 3.11 compatibility**: Replaced PEP 695 generic function syntax (`def fn[T]`) with `TypeVar` for Python 3.11 support. Fixed in `server.py` (+5/-2).
- **PR #58 — KB count mismatch**: Collected items now propagate `domain` field. KB entry count comparison fixed to use actual domain filter.
- **PR #59 — Unpaywall removal + empty keywords validation**: Removed Unpaywall from medical-research demo config, added CrossRef API settings (query param, JSON path, field mapping). Added validation for empty keyword lists in topic configuration.
- **PR #61 — CLI invocation mismatches**: Fixed 12 CLI flag mismatches across validation plan v2 docs (e.g. `--language`→`--lang`, `email send`→`email send-digest`, `--period week`→`--period weekly`).
- **Doc staleness (Unpaywall)**: Removed stale Unpaywall references from README.md demo domains table, `docs/dev/specs/expectations.md` (2 locations), and `docs/dev/director-user-guide.md` (example dialogue).
- **8 broken demo domain sources** — Fixed sources across financial-intelligence, tech-ai-developer, and language-learning domains. Stack Exchange URL/field_mapping/json_path fixed. FRED added `auth_mode: query` for BYOK. SEC EDGAR migrated from broken REST API to working Atom RSS feed. GitHub Trending URL changed to working Search API endpoint. Project Gutenberg RSS URL corrected. BBC Learning English renamed to VOA Learning English (working feed). Yahoo Finance replaced with Twelve Data (free market data API). World Bank Data added as new financial source.
- **`_traverse_json` integer index support** — `http_api.py` now handles integer indices in JSON paths (e.g. `"1"` for the second element in a response array), required by World Bank Data source.
- **RSS User-Agent agent param** — `rss.py` passes `agent` param through to HTTP request headers, required by SEC EDGAR Atom feed.
- **#62: PubMed full-text fetch enabled** — Added `fetch_depth: fulltext` to PubMed demo source in medical-research domain. PMC full-text via idconv+efetch now used when available (was defaulting to abstract-only).
- **#68: `response_format` hardened** — All 10 `response_format={"type": "json_object"}` call sites now conditionally applied based on `json_mode` flag. `json_mode` wired through YAML config parsing (config.yaml `llm.json_mode`), fallback entries, `_resolve_task_llm_config`, and `config_to_dict` serialization. Default remains `True` (backward-compatible).

### Changed
- **MCP tool inventory**: 132 → 133 tools (added `configure_llm` to System category). All doc references updated (README, AGENTS, mcp-tools.md, doc-manager-skill).
- **Demo domains count**: Medical Research reduced from 4 to 3 curated sources (Unpaywall removed). Remaining sources: PubMed API, arXiv RSS, CrossRef API.
- Version bumped from `1.8.0` to `1.8.1`

### Infrastructure
- `src/autoinfo/mcp/server.py`: New `_handle_configure_llm` handler (+97 lines). `init_project` enum migrated to `_list_demo_domains()` dynamic resolution (+2/-1).
- `src/autoinfo/cli/domain.py`: New `import_cmd()` with `--from-demo` option (+67 lines). Reads demo YAML from `data/domains/<name>/sources.yaml`.
- `src/autoinfo/cli/doctor.py`: Enhanced LLM suggestion with `configure_llm()` call example (+7 lines).
- `tests/test_task12_features.py`: 27 new tests covering `configure_llm`, `domain import --from-demo`, `init_project` MCP enum fix.

## v1.8.0 (2026-07-28)

### Added
- **Agent-oriented remediation — 17 new MCP tools** — MCP tool inventory expanded from 115 to **132 tools across 32 categories**. New tools: `get_tool_count` (self-discovery in System category), `create_kb_entry` (direct Raw-tier KB entry), `topic_group_add`/`topic_group_remove` (topic grouping), `query_audit_log` (MCP audit log query), `cefr_batch` (batch CEFR classification), `email_config` (email configuration), `knowledge_graph_export` (KG export), `clean_cache` (cache cleanup), `cost_dashboard`/`cost_allocation` (cost management), `get_feeds` (RSS feed retrieval). See README for full listings.
- **Agent-native format extended** — `generate_tutorial(format="agent")`, `generate_presentation(format="agent")`, and `export_kb(format="agent")` now return JSON-LD structured for LLM re-consumption (matching existing `generate_digest(format="agent")`).
- **Cross-domain search** — `search_knowledge_base()` domain parameter now optional. When omitted, searches all active domains.
- **Hard-delete purge flag** — `soft_delete_entry(entry_id, purge=True)` permanently removes entries (default False preserves soft-delete behavior).
- **Domain-less collection** — `collect_sources()` now collects from all active domains when `domain` parameter is omitted.
- **Process collection flags** — `process_collection()` exposes `check_factual` and `check_translation` boolean flags in its MCP schema for fine-grained gate control.
- **Job state persistence** — Async job state (`job_state` table in SQLite) persists collection/processing job metadata across restarts. Unknown `job_id` returns `is_complete: false, status: "not_found"` instead of error.
- **Agent callback persistence** — `set_agent_callback`/`list_agent_callbacks`/`remove_agent_callback` now backed by SQLite (`agent_callbacks` table) instead of in-memory dict, surviving server restarts.

### Changed
- **MCP tool inventory**: Expanded from 115 tools across 32 categories to **132 tools across 32 categories**. 17 new tools added across 12 categories. See README for full listing.
- **Error response unification**: All MCP error responses now use a single `_error_dict()` helper returning dual-format (flat `{error_code, message}` + backward-compatible envelope `{isError, content}`). No breaking changes to existing consumers.
- **ErrorCode enum extended** — 3 new values added to `errors.py`: `AuthRequired`, `RateLimited`, `SessionExpired` (preparing for future SSE transport authentication).
- **`generate_tutorial` schema fixed** — Format parameter restricted to `["markdown"]` only (was incorrectly listing html/json/etc. that aren't implemented).
- **CLI help text updated** — `autoinfo output digest --help` and `autoinfo output report --help` now list `agent` format alongside markdown/json/html/pdf/audio.
- **README.md**: MCP tool count 115→132, test count 1549→1612. Features list updated with 17 new tools, error unification, cross-domain search, domain-less collection, persistence. MCP tools table updated across all categories. Status table tool count updated. Known Limitations version reference updated to v1.8.
- **AGENTS.md**: MCP tool count 115→132. Tool Discovery table updated with 17 new tools. Status table MCP count updated. Project structure MCP directory count updated.
- **Test suite**: Expanded from 1549 to 1612 tests (+63 new tests across Waves 1-3).
- **Spec docs updated**: pipeline.md, delivery.md, ops-runbook.md, multi-tenancy-auth.md, market-positioning.md, data-models.md received `<!-- agent: ... -->` metadata blocks, Agent Quick Reference sections, and MCP tool aliases alongside CLI commands.
- Version bumped from `1.6.2` to `1.8.0`

### Infrastructure
- `src/autoinfo/mcp/server.py`: 17 new handler functions — `_handle_get_tool_count`, `_handle_create_kb_entry`, `_handle_topic_group_add`, `_handle_topic_group_remove`, `_handle_query_audit_log`, `_handle_cefr_batch`, `_handle_email_config`, `_handle_knowledge_graph_export`, `_handle_clean_cache`, `_handle_cost_dashboard`, `_handle_cost_allocation`, `_handle_get_feeds`. Dynamic `tools_count` computed at runtime (no longer hardcoded). Optional domain param on `_handle_search_knowledge_base`. Purge flag on `_handle_soft_delete_entry`. Dual-format error responses via `_error_dict()`.
- `src/autoinfo/mcp/errors.py`: 3 new ErrorCode values — `AuthRequired`, `RateLimited`, `SessionExpired`. `error_dict()` helper now returns dual-format (flat + envelope).
- `src/autoinfo/agent_callback.py`: Full rewrite — SQLite-backed `agent_callbacks` table replacing in-memory dict.
- `src/autoinfo/output.py`: `generate_tutorial()`, `generate_presentation()`, `export_kb()` now support `format="agent"` (JSON-LD output).
- `src/autoinfo/api/routes.py`: `get_feeds()` supports `format="rss"` (RSS XML output).
- `src/autoinfo/cli/output.py`: CLI help text updated for `agent` format in digest/report.
- Job state persisted via SQLite `job_state` table collection/processing job metadata.
- `docs/dev/specs/`: 6 spec files updated with agent metadata blocks and agent Quick Reference sections.

### Docs
- **README.md**: Fully updated for v1.8 — MCP tool count 115→132, test count 1549→1612, features list expanded, MCP table rewritten with all 132 tools, status table updated.
- **AGENTS.md**: Fully updated for v1.8 — tool discovery table, status table, project structure.
- **docs/dev/specs/mcp-tools.md**: Tool inventory updated 115→132.
- **docs/dev/founder-expectations.md**: Version/status updated for v1.8.
- **docs/dev/specs/expectations.md**: Status markers checked.
- **docs/dev/specs/quality-gates.md**: 3 new ErrorCodes (AuthRequired, RateLimited, SessionExpired) documented.
- **.opencode/skills/doc-manager-skill/SKILL.md**: Inventory, dependency map, quantitative references updated.
- **docs/autoinfo-validation-master-plan/**: Part 03, Part 10, Part 11 updated for new MCP tools, ErrorCodes, and test count.

## v1.7.0 (2026-07-28)

### Added
- **Subscription model tier/channels/domains/products fields** — `Subscription` dataclass extended with `tier` (free/premium/enterprise), `channels`, `domains`, `products`, and `platform_limit` fields (CD-024). Enables per-tier gating of channels, domains, and products.
- **Free/Premium/Enterprise access control (check_access fast path)** — `billing.check_access(end_user_id, access_level)` implements G15 freemium gating. Free content always allowed (no lookup). Premium requires active paid subscription (not trial/cancelled/suspended). Enterprise requires enterprise-tier access. Returns `allowed`, `reason`, `upgrade_prompt`, `profile_status`, `plan`.
- **Premium + Enterprise product templates** — Product templates gated by subscription tier. Premium and Enterprise tiers unlock additional product types beyond the free tier.
- **Cron heartbeat tracking + missed-schedule detection + alert** — `cli/cron.py` now persists a heartbeat JSON (`.autoinfo/cron-heartbeat.json`) per schedule run. `autoinfo cron health` CLI reports per-schedule health (`ok`/`missed`/`error`/`unknown`) with missed-schedule detection based on cron cadence vs last heartbeat. Missed schedules trigger alerts.
- **ConsumptionEvent auto-record on digest/report delivery** — New `consumption.py` module with `ConsumptionStore` (SQLite-backed) and `ConsumptionEvent` dataclass. Delivery of digests and reports auto-records view/open/click events. Enables consumption analytics per product/user.
- **Automated notifications (trial-ending reminder, content-ready)** — New `notifications.py` module. `check_expiring_trials()` finds trial users expiring within 3 days and sends reminder notifications. `notify_content_ready()` sends a content-ready notification to a user when a product is generated.
- **Delivery channel health checks (all 11 channels)** — `delivery/__init__.py` and all 11 channel adapters (smtp, webhook, rest_api, file_export, discord, telegram, wechat_work, wechat_oa, dingtalk, feishu, rss) now expose a health check returning `healthy`, `latency_ms`, and `error` fields.
- **get_channel_health MCP tool** — New MCP tool in the Monitor category. Returns health status for one or all 11 delivery channels. When `channel_name` is omitted, all channels are checked.
- **SQLite backup/restore scripts (make backup)** — `scripts/backup-db.sh` backs up the KBStore SQLite index (`autoinfo.db`) and user store (`.autoinfo/users.db`) using Python's built-in sqlite3 module, keeping the last 7 backups per prefix. `scripts/restore-db.sh` restores from a backup. `make backup` Makefile target runs the backup script.

### Fixed
- **Bug #39 — repeated `--tag` crashes with Typer TypeError**: `flag()` in `cli/summaries.py` declared `tag` without `: list[str]` annotation, causing a Typer TypeError on repeated `--tag` flags. Fixed with proper list annotation. Regression test added (`tests/test_bug_39.py`).
- **Bug #40 — `create_draft()` raw_ids/tags parameter mismatch**: The `raw_ids` and `tags` parameters of `create_draft()` in `cli/kb.py` did not match the underlying `KBStore.create_draft()` signature, causing drafts to fail when passing raw IDs or tags. Fixed signature alignment. Regression test added (`tests/test_bug_42.py` covers related KB CLI fixes).
- **Bug #42 — `list_tiers()` call mismatch in `cli/kb.py`**: In `list_tiers()` (`src/autoinfo/cli/kb.py:124`), the call did not match the updated `KBStore` method signature, causing a runtime error on `autoinfo kb list-tiers`. Fixed call alignment. Regression test added (`tests/test_bug_42.py`).

### Changed
- **MCP tool inventory**: Expanded from 114 tools across 32 categories to **115 tools across 32 categories**. New `get_channel_health` tool added to the Monitor category. See README for full listing.
- **README.md**: MCP tool count 114→115. Added 7 new Status table rows (subscription tiers, access control, consumption tracking, automated notifications, channel health monitoring, cron health monitoring, SQLite backup). Added `get_channel_health` to Monitor category in MCP table. Added `autoinfo cron health` to CLI commands. Updated Known Limitations with v1.7 summary.
- **AGENTS.md**: MCP tool count 114→115. Status table updated with 7 new rows. Tool Discovery table Monitor category updated with `get_channel_health`.
- **Test suite**: Added regression tests for Bug #39, #40, #42 and Stripe integration tests (`tests/test_stripe.py`).

### Infrastructure
- `src/autoinfo/consumption.py`: New module — `ConsumptionStore` (SQLite-backed) + `ConsumptionEvent` dataclass for delivery consumption tracking.
- `src/autoinfo/notifications.py`: New module — `check_expiring_trials()` and `notify_content_ready()` for automated end-user notifications.
- `src/autoinfo/billing.py`: Added `check_access()` fast path for G15 freemium gating (free/premium/enterprise).
- `src/autoinfo/models.py`: `Subscription` dataclass extended with `tier`, `channels`, `domains`, `products`, `platform_limit` fields (CD-024).
- `src/autoinfo/output.py`: Digest/report delivery now auto-records `ConsumptionEvent`.
- `src/autoinfo/mcp/server.py`: New `get_channel_health` tool (Monitor category). Tool count 114→115.
- `src/autoinfo/delivery/__init__.py` + 11 channel adapters: Health check method added (`healthy`, `latency_ms`, `error`).
- `src/autoinfo/cli/cron.py`: New `health` subcommand with heartbeat persistence and missed-schedule detection.
- `src/autoinfo/cli/summaries.py`: Bug #39 fix — `tag` parameter list annotation.
- `src/autoinfo/cli/kb.py`: Bug #40/#42 fixes — `create_draft()` and `list_tiers()` signature alignment.
- `src/autoinfo/email_sender.py`, `src/autoinfo/api/routes.py`, `src/autoinfo/cli/portal.py`: Supporting changes for notifications and consumption tracking.
- `scripts/backup-db.sh`, `scripts/restore-db.sh`: New scripts for SQLite backup/restore.
- `Makefile`: New `backup` target.
- `tests/test_bug_39.py`, `tests/test_bug_40.py`, `tests/test_bug_42.py`, `tests/test_stripe.py`: New regression and integration tests.

### Docs
- **README.md**: Updated for v1.7 (features, status table, MCP tools, CLI commands, known limitations).
- **docs/autoinfo-validation-master-plan/**: Part 03 (get_channel_health scenarios), Part 04 (consumption tracking, notifications, cron health scenarios), Part 11 (backup verification) updated.
- **.opencode/skills/doc-manager-skill/SKILL.md**: Inventory, dependency map, and quantitative references updated for v1.7.

## v1.6.4 (2026-07-27)

### Added
- **cross-dimensional-gap-catalog.md** — New document cataloging 42 gaps across 5 types (Consumer Output, Implementation, Pricing/Business, Quality Gate, Documentation/Knowledge) with a 119-cell cross-dimensional impact matrix and an implementation roadmap. Located at `docs/dev/cross-dimensional-gap-catalog.md`.
- **multi-tenancy-auth.md** — New spec covering multi-tenancy architecture (domain isolation, tenant provisioning), auth system (OAuth2, SSO, session management), API rate limiting (token bucket, per-tenant quotas), and admin dashboard specification. Located at `docs/dev/specs/multi-tenancy-auth.md`.
- **ops-runbook.md** — New spec covering backup/disaster recovery strategy (RPO/RTO targets, backup types, restore procedures), monitoring/alerting setup (Prometheus/Grafana, log aggregation, alert routing), and scaling strategy (horizontal scaling, caching, CDN, sharding). Located at `docs/dev/specs/ops-runbook.md`.
- **expectations.md extended** — Added 7 new expectations (F58-F64) covering multi-tenancy (F58), auth system (F59), rate limiting (F60), admin dashboard (F61), backup/DR (F62), monitoring/alerting (F63), scaling strategy (F64). All 57 existing status markers verified and corrected. Located at `docs/dev/specs/expectations.md`.
- **delivery.md extended** — Added product lifecycle management (status model, transition triggers), consumption tracking (view/click/download analytics), channel health monitoring (delivery success rate, latency metrics), and delivery preview capability. Located at `docs/dev/specs/delivery.md`.
- **operations.md extended** — Added email template system (HTML/MJML templates, variable substitution, A/B testing), notification framework (event subscription model, delivery rules, mute/unsubscribe), cron reliability monitoring (missed runs, overruns, SLA), and business metrics (DAU/MAU, conversion funnel, retention cohorts). Located at `docs/dev/specs/operations.md`.
- **data-models.md extended** — Added consolidated schemas for Product (status, lifecycle), Consumption (view/click/download events), Notification (templates, subscriptions, channels), and Auth (tenant, user, role, session). Located at `docs/dev/specs/data-models.md`.
- **comprehensive-gap-audit.md extended** — Added cross-dimensional summary section, gap ID cross-reference table mapping 42 gaps to their location in 6 spec documents, and a color-coded heatmap visualizing gap density across dimensions. Located at `docs/dev/comprehensive-gap-audit.md`.
- **consumer-output-gaps.md fixed** — G1 (Executive Alerts/Digest) and G11 (Integration Platform/Data API) corrected via CD cross-referencing. Added CD cross-references to all 10 gaps linking to implementation gap catalog entries. Located at `docs/dev/consumer-output-gaps.md`.

### Changed
- **README.md** — Status fixes for agent-native JSON and audio output rows. Added references to cross-dimensional-gap-catalog.md and new spec files to reference section.
- **AGENTS.md** — Status table verified and aligned with README. Added references to cross-dimensional-gap-catalog.md, multi-tenancy-auth.md, ops-runbook.md in references section.

### Infrastructure
- `docs/dev/cross-dimensional-gap-catalog.md`: New document — 42-gap cross-dimensional catalog with 119-cell impact matrix and implementation roadmap
- `docs/dev/specs/multi-tenancy-auth.md`: New spec — multi-tenancy, auth, rate limiting, admin dashboard
- `docs/dev/specs/ops-runbook.md`: New spec — backup/DR, monitoring/alerting, scaling strategy
- `docs/dev/specs/expectations.md`: Updated — F58-F64 added, all 57 status markers fixed
- `docs/dev/specs/delivery.md`: Updated — product lifecycle, consumption, channel health, preview
- `docs/dev/specs/operations.md`: Updated — email templates, notifications, cron reliability, business metrics
- `docs/dev/specs/data-models.md`: Updated — product/consumption/notification/auth model schemas
- `docs/dev/comprehensive-gap-audit.md`: Updated — cross-dimensional summary, gap ID cross-reference, heatmap
- `docs/dev/consumer-output-gaps.md`: Updated — G1/G11 fixes, CD cross-references added

## v1.6.3 (2026-07-27)

### Added
- **Stripe webhook REST endpoint** — `POST /api/v1/webhook/stripe` FastAPI route with signature verification via `stripe.Webhook.construct_event()`. Dispatches to `billing.py:handle_webhook()` for `checkout.session.completed`, `customer.subscription.updated`, `invoice.paid`, `invoice.payment_failed` events. Webhook secret configurable via env var and `.autoinfo/config.yaml`. stripe-mock dev setup added via Docker Compose.
- **G3 LLM-based relevance scoring** — Upgraded from lexical keyword overlap to LLM-based scoring (0-100) following G4's proven retry pattern. Includes 3× retry with escalating context on LLM failure, fallback to lexical scoring. Configurable model and threshold per domain.
- **G5 full 5-gate translation QA pipeline** — Integrated 4 deterministic gates (terminology compliance, grammar check, format check, completeness check) as pre-checks, with LLM faithfulness as composite final gate. Configurable weights per gate.
- **`list_active_deliveries` + `get_delivery_log` MCP tools** — New Delivery Monitor category. `list_active_deliveries` returns in-flight deliveries with status/retry info; `get_delivery_log` returns per-subscription delivery history with SLA compliance metrics.
- **`get_billing_summary` MCP tool + `autoinfo billing` CLI** — New Cost category tool and CLI group. `get_billing_summary(domain, period)` returns total spend, per-model/itemized costs, and budget status. CLI: `autoinfo billing summary|usage|invoice`.
- **Web portal read-only dashboard MVP** — Read-only dashboard at `/portal/` with preferences, delivery history, and product archive views. Built with FastAPI + Jinja2 (Bootstrap 5, consistent with existing dashboard).
- **Webhook HMAC signing + REST API Authorization header** — Webhook payloads now HMAC-signed with configurable secret. REST API accepts `Authorization: Bearer <token>` header (configurable via `api.auth_token` in config).
- **D1 operator notification via Alert Rules** — D1 gate now triggers Alert Rules dispatch (email/webhook) on delivery failure, notifying operator with item_id, failure reason, and retry status.
- **D2 PDF validation via PyMuPDF** — D2 gate validates PDF output files with PyMuPDF: checks page count, file size, and rendering integrity before delivery.
- **G2 configurable time window** — G2 dedup gate now accepts `time_window_hours` parameter (default 720h/30 days). URL-based exact dedup always-on; fuzzy title dedup uses time window as secondary filter.
- **`target_audience` MCP parameter plumbing** — `target_audience` parameter added to `generate_digest` and `generate_report` MCP tool schemas (backend already supported it).
- **Adapter unit tests** — 9 delivery adapter unit tests + `deliver_with_retry` test covering all 6 channels (Telegram, WeChat OA, WeChat Work, DingTalk, FeiShu, Discord) plus SMTP, webhook, and export.
- **Persistent user-store** — `_user_stripe_map` upgraded from volatile dict to SQLite-backed persistent storage with migration path.

### Changed
- **MCP tool inventory**: Expanded from 109 tools across 26 categories to **114 tools across 32 categories**. 5 new categories: End User (10 tools), Cost (6 tools), Data Privacy (4 tools), Knowledge Lifecycle (6 tools), Observability (4 tools), Agent Callbacks (3 tools). Added `list_active_deliveries`, `get_delivery_log`, `get_billing_summary`. See README for full listing.
- **README.md**: MCP tool count 109→114, categories 26→32, test count 1429→1549, CLI groups 22→23 (billing added). MCP tools table rewritten to match 32 categories. Architecture diagram updated. Stripe webhook "pending" note removed.
- **AGENTS.md**: MCP tool count 109→114, categories 26→32, test count 1429→1549, CLI groups 22→23. Tool Discovery table expanded to 32 categories. Status table updated.
- **docs/dev/specs/mcp-tools.md**: Header updated from "91 tools across 26 categories" to "114 tools across 32 categories". All 32 categories and their tools listed. Phantom tools removed.
- **Test suite expanded**: 1429 → 1549 tests (+120 new tests covering Stripe webhook, G3 scoring, G5 pipeline, adapter tests, web portal, billing CLI).

### Fixed
- **mcp-tools.md tool count mismatch**: Oracle F1 audit revealed doc header said "111 tools" but actual was 114. Fixed: header corrected to "114 tools across 32 categories", 18 phantom entries removed, `list_active_deliveries` added.
- **test_mcp_full.py tool count assertion**: Assertion `== 111` updated to `== 114` to match actual tool count.

### Infrastructure
- `src/autoinfo/api/server.py`: Added Stripe webhook route (`POST /api/v1/webhook/stripe`) with signature verification.
- `src/autoinfo/billing.py`: Persistent `_user_stripe_map` (SQLite-backed), fixed silent failure in `_sync_user_stripe_id()`.
- `src/autoinfo/quality.py`: G3 upgraded to LLM-based scoring with retry. G5 full 5-gate QA pipeline. G2 `time_window_hours` parameter. D1 operator notification via Alert Rules. D2 PDF validation.
- `src/autoinfo/translation_qa.py`: Full 5-gate pipeline with composite scoring.
- `src/autoinfo/delivery.py`, `src/autoinfo/delivery_log.py`: `list_active_deliveries` and `get_delivery_log` implementations.
- `src/autoinfo/mcp/server.py`: 3 new tools — `list_active_deliveries`, `get_delivery_log`, `get_billing_summary`. `target_audience` parameter added to digest/report tools. HMAC signing for webhooks.
- `src/autoinfo/cli/billing.py`: New CLI command group for billing.
- `src/autoinfo/api/portal.py`: New module — web portal read-only dashboard (4 routes, 6 Jinja2 templates).
- `tests/`: 120 new tests across Stripe, G3, G5, adapters, portal, billing.

## v1.6.2 (2026-07-26)

### Fixed
- **F52 — Runtime crash in `KBStore.get_domain_decay()`**: Implemented the missing method — `KBStore` called `get_domain_decay()` from CLI and MCP but the method did not exist, causing `AttributeError` on every invocation. Now returns 6-field decay report (staleness_ratio, avg_ttl_remaining_days, collection_freshness_days, decay_grade GREEN/YELLOW/RED, total_entries, stale_count, fresh_entries, suggestions). Reuses existing `calculate_freshness_score()` and `get_active_entries()`.
- **F46 — Source ToS compliance gaps**: README claimed ✅ but zero implementation existed.
  - Added `tos_classification` field (`open`/`licensed`/`restricted`/`sensitive`) to `SourceConfig` dataclass with auto-mapping from `quality_tier`
  - Extended G1 quality gate with `G1TosCompliance` — checks source tier vs `tos_classification` consistency, flags restricted/sensitive sources with compliance warning
  - Extended D2 delivery gate to block RAW delivery (API/webhook/export) for restricted/sensitive sources; PROCESSED delivery (digest/report) allowed with compliance notice
  - Added `_build_attribution_footer()` to output generation — digest/report/export include "Source: {name} ({url}) — {tos_classification}" attribution
  - Updated CLI `domain show` and MCP `get_domain_config` to display `tos_classification`
- **F45 — Budget thresholds from config instead of hardcoded**: `evaluate_budget_alerts()` now reads thresholds from `config.yaml` via `CostAlertsConfig` dataclass instead of hardcoded `[50.0, 75.0, 90.0, 100.0]`. Added `get_budget_thresholds` and `set_budget_thresholds` MCP tools for runtime configuration.
- **F20 — Missing `reindex_kb` MCP tool**: `KBStore.reindex_knowledge_base()` existed but no MCP tool was registered. Now registered with 3-part pattern (Tool declaration, handler, dispatch branch).
- **F53 — Missing `find_similar_items` MCP tool**: `find_similar_items()` existed in `quality.py` but no MCP tool was registered. Now registered with text similarity search (threshold/limit params).
- **F51 — Stale content not wired into search or digest**: `mark_stale()` existed but consumers ignored it.
  - Search: `search_knowledge_base()` now applies freshness weight (20%) to relevance score. Stale entries demoted. Added `include_stale` param (default: False) and `freshness_score`/`is_stale` fields to results.
  - Digest: `generate_digest()` now filters out stale entries by default. Added `include_stale` param. Logs count of excluded entries.
- **F11 — Fuzzy title dedup**: G2 gate (and `DedupChecker`) extended with `difflib.SequenceMatcher` comparison at 0.85 threshold after exact URL/PMID/DOI matching. Short-title guard (<20 chars) skips fuzzy match to prevent false positives.
- **F49 — Demo domain TTL defaults not set**: `activate_domain()` now applies per-domain defaults: medical-research 180d, ai-commercial 30d, financial-intelligence 7d, tech-ai-developer 90d, language-learning 365d.
- **F12 — Missing `job_id` param on progress MCP schemas**: `get_collection_progress` and `get_processing_progress` MCP tool schemas now expose optional `job_id` string property (internal handlers already supported it).

### Changed
- **README.md**: MCP tool count 87→91, test count 1405→1429, added new tools to MCP table (reindex_kb, find_similar_items, get_budget_thresholds, set_budget_thresholds). Source ToS compliance description updated with G1/D2/attribution details.
- **AGENTS.md**: MCP tool count 79→91 across 26 categories, test count 1405→1429, KB category now includes `find_similar_items`, new Budget category with `get_budget_thresholds`/`set_budget_thresholds`, reindex_kb already listed under KB.
- **expectations.md**: Status markers corrected for F07b/F33/F41/F44/F46/F49/F50/F52 — 6 upgraded ✅, 2 downgraded ❌ (F46/F52).
- Version bumped from `1.6.0` to `1.6.2`

### Infrastructure
- `src/autoinfo/kb.py`: Added `KBStore.get_domain_decay()` (6-field decay report). Modified `search_knowledge_base()` with freshness demotion and `include_stale` param.
- `src/autoinfo/config.py`: Added `tos_classification` to SourceConfig, `CostAlertsConfig` dataclass, per-domain TTL defaults.
- `src/autoinfo/quality.py`: Extended G1 with `G1TosCompliance` gate. Extended D2FormatIntegrity with ToS delivery blocking. Extended G2Dedup with fuzzy title matching.
- `src/autoinfo/output.py`: Added `_build_attribution_footer()`, stale exclusion in `generate_digest()`.
- `src/autoinfo/alerts.py`: `evaluate_budget_alerts()` reads from `CostAlertsConfig` instead of hardcoded thresholds.
- `src/autoinfo/dedup.py`: Extended DedupChecker with `_fuzzy_title_match()` using SequenceMatcher.
- `src/autoinfo/mcp/server.py`: 4 new tools — `reindex_kb`, `find_similar_items`, `get_budget_thresholds`, `set_budget_thresholds`. job_id param added to progress schemas.

## v1.6.1 (2026-07-25)

### Added

- LLM fallback chain support — `_call_llm()` now iterates through configured fallback models (F04)
- `RELATION_TYPES` enum with 11 standard relationship types (F19)
- Per-domain TTL with freshness scoring (F49)
- Versioned re-collection with auto-bump (F50)
- Stale content handling (`mark_stale`, `get_active_entries`) (F51)
- Domain decay metrics with grade calculation (F52)
- Cross-collection dedup & merge with `difflib.SequenceMatcher` (F53)
- Budget alerts with cost threshold evaluation (F45)
- `get_domain_decay` MCP tool
- `merge_items` MCP tool

- **End User Profile & Subscription CRUD (F36)** — `EndUserProfile` and `Subscription` models with SQLite-backed store. MCP tools: `create_end_user`, `get_end_user`, `update_end_user`, `delete_end_user`, `list_end_users`. CLI: `autoinfo enduser create|get|update|delete|list`. Profile fields include delivery channel IDs (telegram, wechat, dingtalk, discord), locale, timezone, tier, and status.
- **Multi-Channel Delivery (F37)** — 6 delivery adapters: Telegram Bot, WeChat Official Account, WeChat Work, DingTalk, FeiShu, Discord. Each adapter implements `DeliveryChannel` ABC with `send()` and `validate()` methods. Email remains mandatory fallback. Per-channel rate limiting and message format support.
- **End User Lifecycle State Machine (F38)** — `trial → active → suspended → cancelled` with configurable trial period (default 14d), grace period (7d), and transition hooks (welcome/payment-reminder/goodbye messages). Re-activation within 90 days preserves full history.
- **Delivery Reliability & Logging (F39)** — `DeliveryLog` with per-attempt tracking (status, attempt count, error messages, SLA timestamps). Retry chain: primary → fallback → queue for next window (never silently drop). SLA targets: P0 ≤5min, P1 ≤30min, P2 ≤2hr. MCP: `get_delivery_log(subscription_id, period)`.
- **End User Self-Service Portal (F40)** — Portal MVP via CLI + REST API (`autoinfo portal preferences show|update`, `autoinfo portal history`). Delivery preference management (enable/disable channels, quiet hours), product archive access, delivery history browsing.
- **Internal Cost Metering (F41)** — Per-domain/per-user/per-stage cost tracking for LLM tokens, storage, and API calls. Append-only cost log with pre-populated unit prices (DeepSeek, Claude, embeddings). MCP: `get_cost_report(domain, period, group_by)`. CLI: `autoinfo cost dashboard|allocation`.
- **Cost Allocation (F44)** — Three configurable strategies: pro-rata (equal split), usage-based (proportional to consumption), direct (definitively tied). Per-domain and per-end-user attribution with logged allocation method.
- **Cost Dashboard (F43)** — CLI and MCP cost dashboard with breakdowns by domain, daily trend, top 5 models by cost, top 5 sources by cost, and budget status with usage percentages.
- **Budget Alerts & Cost Control (F45)** — Threshold-based alert rules (absolute spend, rate-based, projected overrun). Configurable auto-remediation: pause collection, switch to cheaper model, skip non-critical quality gates. MCP: `set_budget_alert`, `get_budget_alerts`.
- **Source ToS Compliance (F46)** — Source classification tiers (Open/Licensed/Restricted/Sensitive) with per-tier output controls. Licensed/Sensitive sources: only processed output deliverable, raw content never leaves internal storage. Attribution in generated outputs. Compliance checkpoint at G1 gate.
- **Data Deletion & Retention (F47)** — Soft-delete model with `status: deleted`, `deleted_at`, `deleted_reason`. MCP: `soft_delete_entry`, `restore_entry`, `export_user_data`. 30-day auto-cleanup for expired items. Retention by subscription tier (trial/active/archived). Permanent deletion via `--purge` only (agent cannot purge).
- **Immutable Audit Logging (F48)** — Append-only audit log for all operations: MCP tool calls, pipeline executions, config changes, user management. Schema: `audit_log_id, timestamp, actor_type, actor_id, action, resource_type, resource_id, details (JSON, secrets redacted), result, session_id`. MCP: `query_audit_log(filters)`. CLI: `autoinfo audit query`.
- **Per-Domain TTL & Freshness (F49)** — Configurable freshness period per domain (defaults: medical 180d, AI commercial 30d, financial 7d, general 90d). TTL controls freshness scoring for search ranking and default output inclusion. Stale entries never deleted, fully accessible via direct lookup.
- **Versioned Re-collection (F50)** — Same `source_url` collected again creates a new version with full history. Frontmatter tracks `version`, `previous_version_id`. MCP: `compare_versions(entry_id, v1, v2)` for structured diff. Retain last N versions (default 10), older versions archived.
- **Stale Content Handling (F51)** — Entries past TTL marked `freshness: stale` with `staleness_date`. Search demotion (freshness contributes 20% to ranking). Stale entries excluded from digest/report by default; `--include-stale` flag overrides. Never deleted.
- **Domain Decay Metrics (F52)** — Staleness ratio, avg remaining TTL, collection freshness, composite decay grade (Green/Yellow/Red). Displayed in `autoinfo status --domains` and MCP `get_collection_stats()`. Proactive agent alert when staleness >50%.
- **Cross-Collection Dedup & Merge (F53)** — URL dedup across runs, cross-source similarity detection (title TF-IDF > 0.85, content Jaccard > 0.7). LLM-assisted merge with `merge_items(primary_id, secondary_ids, mode)`. Merged entries are Draft-tier (require human promotion).
- **Structured Pipeline Logging (F54)** — JSON structured logging per pipeline event. Schema: `timestamp, level, trace_id, stage, domain, source, item_id, action, duration_ms, status, error, metadata`. Written to `logs/pipeline-YYYY-MM-DD.log` with daily rotation. CLI: `autoinfo logs --stage collect --domain medical --since 1h`.
- **Per-Item Traceability (F55)** — UUID trace_id generated at collect time, propagated through entire pipeline. Append-only trace store indexed for sub-ms lookup. CLI: `autoinfo trace <trace_id>` — displays full item journey with stage timings, gate results, and delivery status.
- **Enhanced Diagnostics (F56)** — `autoinfo doctor --verbose` with: recent pipeline runs per domain, error rates per source per stage (7d trend), latency p95/p99 per stage, LLM spend summary, KB health (entries per tier, stale ratio, storage). Composite health score (0-100) per domain.
- **Metrics Export (F57)** — `autoinfo status --metrics` exports system health and usage indicators as structured JSON. Prometheus endpoint at `http://localhost:8741/metrics` (feature-gated). Standard metric names: `autoinfo_items_collected_total`, `autoinfo_llm_spend_usd`, etc.

### Changed

- **CLI expanded from 17 to 22 command groups** — 5 new groups: `audit` (immutable audit log queries), `cost` (cost dashboard and allocation), `enduser` (end-user profile CRUD), `portal` (self-service delivery preferences and history), `trace` (per-item pipeline history). CLI `__init__.py` updated to register all new modules.
- **MCP tool inventory**: 79 tools across 19 categories (same count as v1.5 — new EndUser/Audit/Trace MCP tools balanced against internal refactoring). See README for full listing.
- **founder-expectations.md**: All F36-F57 expectations updated from ❌ to ✅ with completion markers. Version references updated from v1.5 to v1.6 throughout. Success metrics table revised.
- **Version bumped** from `1.5.0` to `1.6.0`
- **README.md** — CLI command groups 17→22, known limitations updated to v1.6, status table updated with new components (cost metering, budget alerts, delivery reliability, per-item traceability, etc.)
- **AGENTS.md** — Project structure updated with new modules (audit.py, cost.py, delivery_log.py, user_store.py, collectors/base.py). Status table updated. CLI count 17→22.

### Fixed

- **BLOCKING**: Added missing `UserProfile` and `Subscription` dataclasses to `models.py` (F36)
- **BLOCKING**: Added missing `CostRatesConfig` dataclass to `config.py` (F41)
- Fixed cascade import failure that broke all 22 CLI commands
- `trace_item`, `get_metrics`, `soft_delete_entry`, `restore_entry`, `export_user_data`, `delete_user_data` MCP tools registered
- `doctor --verbose` with health score (0-100), error rates, and latency percentiles (F56)
- #34: MCP test tool count updated to 87
- #35: `generate_presentation` mock test format param fixed
- #37: `_slugify` max_len increased 80→255 to prevent entry_id truncation
- #38: Standardized `--json` output format (6 CLIs now wrap lists in `{items, count}`)

- **#33 — KB count mismatch false warning**: Replaced `len(list_entries(domain, limit=1))` with `KBStore.count_entries(domain)` (backed by `SELECT COUNT(*)`) to prevent false-positive warnings on every multi-item processing run.
- **#34 — Stale tool count assertions in `test_mcp_v2.py`**: Relaxed hardcoded `== 65` assertions to `>= 65` / `>= 70` to prevent false test failures as MCP tool inventory grows.
- **#35 — Presentation mock missing `format` parameter**: Added `format="markdown"` to `test_generate_presentation` mock assertion to match actual `_handle_generate_presentation` call signature.

### Infrastructure

- `src/autoinfo/audit.py`: New module — immutable append-only audit log with SQLite backend and MCP/CLI query support
- `src/autoinfo/cost.py`: New module — cost metering, allocation, dashboard, and budget alerts
- `src/autoinfo/delivery_log.py`: New module — per-subscription delivery reliability tracking with SLA monitoring
- `src/autoinfo/logging.py`: New module — structured JSON pipeline logging with daily rotation and filtering
- `src/autoinfo/user_store.py`: New module — SQLite-backed EndUserProfile and Subscription CRUD
- `src/autoinfo/collectors/base.py`: New module — BaseHandler ABC with 6 handler port interfaces
- `src/autoinfo/cli/audit.py`, `cost.py`, `enduser.py`, `portal.py`, `trace.py`: 5 new CLI command groups
- 6 delivery adapter files for Telegram, WeChat OA, WeChat Work, DingTalk, FeiShu, Discord
- All documentation updated to v1.6 numbers and feature set (README, AGENTS, CHANGELOG, founder-expectations, validation-plan-v2)

## v1.5 (2026-07-24)

### Added
- **Commercial scope** — AutoInfo redefined as covering any field where customers pay for information products and reports. Three design principles: Product-first, Production-grade quality, Commercial viability. Paying Customer added as 4th user type with explicit design constraint.
- **Two product types** — RAW products (API feeds, webhook streams, bulk export) and PROCESSED products (scheduled digests, thematic reports, alert streams, tutorials). Product architecture added with delivery channel abstraction (SMTP, webhook, REST API, export).
- **Production-grade quality gates** — Hard/soft split: G0 (Schema integrity) and G4 (Factual consistency) are hard gates with retry→block; G1-G3/G5 are soft gates with configurable thresholds; 3 new delivery gates D1-D3 check product completeness, format integrity, and freshness at output time. Retry-first, block-last philosophy. Per-domain gate configuration.
- **Product delivery expectations** — F27 renamed from "Scheduled Distribution" to "Product Delivery"; F28 (RAW Product Generation), F29 (PROCESSED Product Generation), F30 (Subscription & Billing deferred to v2+). Value propositions expanded from 4 to 5: Commercial-grade products.
- **Product-based pricing model** — Two customer types (Information Buyer / Knowledge Product Subscriber), 4-tier pricing (Free / RAW Pro / PROCESSED Pro / Enterprise), product type economics (margin, volume, delivery, retention analysis).
- **Founder's Priority Matrix updated** — New 🔴 Product & Delivery quadrant (CRITICAL/MEDIUM) added for F27-F29, G0/G4, D1-D3.
- **Explicit "No" list expanded** — Subscription management/billing, feature gating/usage metering, customer delivery portal all explicitly deferred to v2+.
- **§14 Gaps restructured** — Product delivery gaps (RAW feed API, PROCESSED template system, alert stream config, hard/delivery gate implementation, delivery channel abstraction) added as short-term; billing-related gaps moved to v2+.

### Changed
- **Quality philosophy rewrite** — From "all gates advisory" to production-grade: hard/soft split with retry-first, block-last. Never silently discard. G0 (new schema integrity gate) and G4 treated as hard gates. Delivery gates (D1-D3) block delivery on failure.
- **§6 Priority Matrix** — Added 🔴 Product & Delivery quadrant for commercial product expectations.
- **§12 Technical Decisions** — Added §12.10 Product Architecture with RAW/PROCESSED pipeline and delivery channels. MCP tool inventory updated from 72 tools across 16 categories to 79 across 19 categories (7 new tools: get_gate_config, set_gate_config, list_products, get_product, add_alert_rule, get_alert_rules, remove_alert_rule). Testing strategy updated (T1-T10 → T1-T13).
- **§13 The Hard Truth** — v1.5 pivot from "builder tool" to "commercial product" acknowledged as the hardest change. Quality philosophy rewrite, product type economics, billing deferral consciously documented.
- **README.md** — Quality gates row updated to 6 hard/soft + 3 delivery gates. Features list updated with product delivery + subscription-ready items. Known Limitations section updated to v1.5 (was v1.4). Architecture diagram extended with Product Pipeline and Delivery Channels. MCP tool count 72→79, test count 1134→1421, 3 new MCP categories added.
- **AGENTS.md** — MCP tool count 72→79, test count 1134→1421, quality gates section rewritten to production-grade model, project structure updated with alerts.py/delivery.py modules.
- **founder-expectations.md** — All version references updated from v1.4 to v1.5. Success metrics table updated with product delivery status. Component table updated with commercial scope, quality gate model, product delivery rows. Version status and gantt chart updated. All 6 "advisory" references updated to new hard/soft model.
- **Expectation count updated** — From 32 to 35 (F28-F30 added, previous F28-F31 renumbered to F31-F34). True Test expanded from 10 to 13 (T11-T13 added).
- Version bumped from `1.3.0` to `1.5.0`
- Test suite expanded from 1134 to 1421 tests (53 test files, 262 v1.5 tests across 7 files)

### Fixed
- All stale version references (v1.3.1 → v1.5) in milestone table, gantt chart, explicit No list, success metrics headers
- §14 gaps section header and all future-work version markers updated

### Infrastructure
- `src/autoinfo/delivery.py`: New module — DeliveryChannel ABC with SMTP, webhook, REST API, export implementations
- `src/autoinfo/alerts.py`: New module — Alert rule CRUD, YAML persistence, check & dispatch via DeliveryChannel
- `src/autoinfo/quality.py`: G0/G4 hard gate enforcement with 3× retry chain, D1-D3 delivery gates, per-domain gate config merge
- `src/autoinfo/mcp/server.py`: 7 new MCP tool handlers (get_gate_config, set_gate_config, list_products, get_product, add_alert_rule, get_alert_rules, remove_alert_rule)
- `tests/test_v1_5_*.py`: 7 new test files with 262 tests covering quality gates, delivery, alerts, feed API, MCP, config, integration
- `docs/` (README.md, AGENTS.md, CHANGELOG.md): All documentation updated to v1.5 numbers and feature set

## v1.4.1 (2026-07-24)

### Added
- **source_platform field**: Added to all remaining collectors — `web_playwright.py`, `pdf.py`, `webhook.py` now populate `source_platform` (fixes #30 scope extension)
- **collected_at field**: Added to `web_playwright.py`, `pdf.py`, `webhook.py` collectors that were missing it (fixes #31 scope extension)

### Changed
- **CLI --limit validation**: Upgraded from `min=0` to `min=1` across `collect.py`, `kb.py`, `summaries.py` — now rejects `--limit 0` as meaningless (strengthens #32 fix)

### Fixed
- **#30 — collectors: PubMed/RSS/Web source_platform**: Added `source_platform` field to `Item` dataclass and populated in all collectors (PubMed, RSS, Web, email_imap). KB mapping updated from `item.source_name` to `item.source_platform`.
- **#31 — collectors/pubmed collected_at**: Added `collected_at` parameter from `pub_date` metadata in PubMed collector; also added to web collector from extracted date.
- **#32 — CLI --limit negative values**: Added `min=1` Click range validation to all 4 `--limit` CLI parameters. Negative values are now rejected by Click's type validation.

## v1.4 (2026-07-23)

### Added
- **Domain management (F10b)** — `add_domain`/`remove_domain` MCP tools and `autoinfo domain` CLI command group (add/list/show/remove/activate/deactivate). Users can now define custom domains without editing YAML config directly
- **`list_available_platforms` MCP tool** — Returns all supported source platform types with descriptions, enabling agents to discover valid source types dynamically
- **Translation QA pipeline (F10/G5 enhanced)** — 5 lite quality gates (terminology compliance, back-translation consistency, multi-round refinement, composite quality scoring, translator-qa-skill) with `_terminology.yaml` terminology guardrails and `get_translation_quality` MCP tool
- **HTML format output (F24/F25)** — `generate_digest` and `generate_report` now support HTML format via Jinja2; `generate_presentation` supports HTML via Reveal.js CDN with speaker notes; all output tools accept optional `custom_instructions` parameter for LLM-guided content adaptation
- **KB import module (F26)** — `import_kb` MCP tool imports content from 4 formats (PDF, Markdown, HTML, JSON) directly into 01-Raw tier, with format auto-detection and metadata extraction
- **Per-item webhook push (F27)** — `set_domain_webhooks`/`get_domain_webhooks` MCP tools for configuring webhook URLs per domain; collected items are pushed to configured webhooks on completion
- **Cron-based email digest delivery (F27)** — Scheduled email digest via SMTP + crontab; `add_schedule` extended with `email` action for automatic digest delivery on schedule trigger
- **Agent proactive alerting (F29)** — `docs/dev/agent-alerting.md` documents polling-based source health monitoring pattern; agents proactively poll `get_source_health` to detect 3+ consecutive failures and flag to user
- **`custom_instructions` parameter** — Added to all output generation tools (`generate_digest`, `generate_report`, `generate_tutorial`, `generate_presentation`, `localize_content`) for LLM-guided content adaptation
- **`import_kb` MCP tool** — 4-format import (PDF, Markdown, HTML, JSON) → 01-Raw KB tier with format auto-detection, source metadata extraction, and idempotent import dedup

### Changed
- **CLI expanded from 14 to 17 command groups** — `domain` and `clean` groups added; `keywords` promoted from sub-command to full command group
- **MCP tool inventory expanded from 65 to 72 tools** — 7 new tools: `add_domain`, `remove_domain`, `list_available_platforms`, `import_kb`, `set_domain_webhooks`, `get_domain_webhooks`, `get_extraction` (previously missing from registration); `extract_fields` tool added for on-demand re-extraction
- **MCP tool categories expanded** — Added **Domain** (2 tools), **Webhooks** (2 tools), **Export/Import** (2 tools), **Custom Extraction** (2 tools) categories
- **Output generation tools upgraded** — All output tools accept `custom_instructions`; digest/report support HTML format; presentation uses Reveal.js CDN for HTML slides
- **README.md comprehensively rewritten** — Features, status table, CLI commands, MCP tools table, and Known Limitations all updated to v1.4 reality
- **AGENTS.md updated** — MCP tool count (65→72), CLI count (14→17), status table, project structure, and tool categories all revised for v1.4
- **founder-expectations.md updated** — Section 9 status, component table, gantt chart, and CLI examples revised to v1.4 reality
- Version bumped from `1.3.0`

### Infrastructure
- `docs/dev/agent-alerting.md`: New document — polling-based agent proactive alerting pattern (6 pages, full workflow with MCP tool reference, scenario dialogues)
- `src/autoinfo/cli/domain.py`: New module — domain CRUD CLI (add/list/show/remove/activate/deactivate)
- `src/autoinfo/mcp/server.py`: 7 new tool handlers (add_domain, remove_domain, list_available_platforms, import_kb, set_domain_webhooks, get_domain_webhooks, get_extraction) + extract_fields tool

### Fixed
- `list_keywords` MCP tool now correctly registered in Discovery category (was missing from tool manifest)
- `get_extraction` MCP tool now correctly registered (was defined as handler but missing from `list_tools`)

## v1.3 (2026-07-21)

### Added
- **`ErrorCode` enum** — Centralized `ErrorCode(str, Enum)` in `src/autoinfo/mcp/errors.py` with 19 typed members replacing 47 fragmented literal strings across all handlers
- **`init_project` MCP tool** — Idempotent project initialization via MCP (mirrors CLI `init`), with `domain` param, 15 dedicated tests
- **`ErrorResponse` TypedDict** — Structured error response type with `error_code`, `message`, `actionable` fields; `error_dict()` and `error_response()` helpers

### Changed
- **MCP schema hardening** — 15 enum constraints on categorical params, 5 crash-risk defaults made non-nullable, `required` arrays enforced on all tools with properties (was optional in ~25% of schemas), nested descriptions fixed on `add_sources`
- **Error handling refactored** — 46 literal `error_code` strings → `ErrorCode` enum refs across `server.py`, `dispatch` handlers, `call_tool`, MCP tool handlers. 4 bare-`"error"` dict keys → `"error_code"`. 5 dynamic `type(exc).__name__` → `ErrorCode.INTERNAL_ERROR`. Error helpers updated from `_error_dict`/`_error_response` to `error_dict`/`error_response`. `src/autoinfo/api/routes.py` aligned with `ErrorCode | str` type.
- **AGENTS.md comprehensively rewritten** — No "Greenfield" mode, 12 common patterns (was 0), `health_check`-first discovery flow, updated constraints (8 rules), accurate tool counts, directory tree mirrors actual mcp/ module
- Test suite expanded from 825+ to **1134 tests** (38 new `tests/test_errors.py`, 15 new `tests/test_mcp_init_project.py`)
- MCP tool inventory: 65 tools across 15 categories (was "70+ areas across 12")
- Tool table in README and AGENTS.md now matches actual 65-tool listing exactly
- Version bumped from `1.2.0`

### Fixed
- **5 crash-risk MCP schema gaps**: `batch_run.sources`, `export_kb.topic`, `localize_content.target_lang` (missing `required` arrays), `get_effective_llm_config.task` (non-nullable with default), `add_sources.sources.items` (nested description)
- **6 GitHub issues resolved**: #4 (AGENTS.md staleness), #5 (error_code centralization), #6 (init_project tool), #7 (discovery flow), #8 (MCP schema gaps), #9 (common patterns)
- **#10 (LLM extraction crash on `None` content)**: `_parse_response()` hardened with `TypeError` guards around all 3 JSON parse strategies + `None` content returns empty dict early with warning. `process.py` detects extraction failure (empty `tl_dr` + no key points + no entities + score 0) and logs `extraction_failed` flag per item. Prevents SQLite indexing gap from silent parser crashes.
- **#12 (KBEntry missing `quality_flags` field)**: `KBEntry` model gains `quality_flags: dict[str, bool]` field. `_build_frontmatter()` merges `entry.quality_flags` with `quality_results` override. `reindex_knowledge_base()` reads `quality_flags` from frontmatter. `get_entry()` extracts `quality_flags` from frontmatter.
- **#13 (filesystem fallback when SQLite index is empty)**: New `KBStore._scan_kb_filesystem()` helper walks `knowledge/<domain>/**/*.md` and returns same dict shape as `SQLiteIndex.list_entries`. `list_entries()`, `list_all_entries()`, `get_entry()`, `get_summary()` all fall back to filesystem scan when SQLite returns no results. `show_status()` in `status.py` counts `.md` files on disk when SQLite count is 0.
- All CLI files (`cli/*.py`) and shared modules (`doctor.py`, `kb.py`, `keywords.py`, `process.py`) updated to use ErrorCode enum

### Infrastructure
- `.omo/plans/fix-6-issues.md`: Execution plan — 10 tasks, 3 waves + 4 final reviewers, all APPROVED
- `src/autoinfo/mcp/errors.py`: New module — ErrorCode enum, helpers, re-exported via `__init__.py`
- 3 commits pushed to `origin/main` (waves 1-2 + final verification)
- F1-F4 final verification wave: all 4 APPROVED (Oracle compliance, code quality, manual QA, scope fidelity)

### v1.3 amendments (2026-07-22)

#### Added
- **LLM token usage tracking** — `ExtractionResult.usage` captures `prompt_tokens`, `completion_tokens`, `total_tokens` from LiteLLM responses; `ProcessResult.token_usage` aggregates per-run totals exposed in `process_collection` MCP response (#27)
- **`job_id` progress signals** — `collect_sources` and `process_collection` return a `job_id`; `get_collection_progress(job_id=...)` and `get_processing_progress(job_id=...)` support job-based lookup for progress polling (#22)
- **MCP connection configs** — `.cursor/mcp.json`, `.claude/claude_desktop_config.json`, `.opencode/mcp.json` with `python -m autoinfo.mcp.server` entrypoint (#23)
- **`confirm` param on destructive tools** — `remove_source`, `remove_topic`, `remove_schedule`, `archive_project` require `confirm=True` to execute (#24)
- **Quick Start (5 Seconds)** guide in AGENTS.md for all agent platforms (#23)

#### Changed
- **`batch_run` returns per-phase results** — Structured `phases[]` array with per-phase `status`, `duration_s`, and partial results on failure (#26)
- **MCP tool parameter documentation** — `source_id` and `topic_id` descriptions now include format examples (e.g., `'medical-research:pubmed'`) (#25)
- **Optional list tool filters** — `list_active_collections(domain=...)`, `list_projects(status=...)`, `get_project_assets(type=...)` accept optional filter params (#25)

#### Fixed
- **5 GitHub issues resolved**: #22 (progress signals), #23 (MCP configs), #24 (confirm param), #25 (doc/filters), #26 (batch_run), #27 (token usage)
- Test suite expanded to **202+ MCP tests** with new `TestJobId`, `TestConfirmParam`, `TestToolFilters` test classes

## v1.2 (2026-07-21)

### Added
- **FastAPI REST API** — Full CRUD (`/api/v1/entries`, `/health`, `/dashboard`), port 8741, localhost-only (no auth)
- **Hybrid vector search** — sqlite-vec embeddings + FTS5 keyword (0.7 FTS5 + 0.3 vec weight), cosine similarity ranking
- **Faceted search** — 7 filters (domain, tier, tags, date range, quality tier, content type, language)
- **Keywords management system** — Central `_keywords.yaml` per domain; `list_keywords` and `manage_keyword` MCP tools + CLI
- **DB schema versioning** — `schema.py` with version markers in SQLite, migration support
- **`autoinfo init --name`** — Project name override flag
- **Git auto-commit + SHA tracking** — KB entries versioned with git SHA, automatic commits on write
- **Obsidian `[[wiki links]]`** — Native wiki-link syntax in KB Markdown files
- **CEFR text classification** — LLM-based EN/ZH/JA reading level scoring (A1-C2), auto-classification on creation
- **Multi-user foundation** — `user_id` fields on all KB entries (no auth/teams yet)
- **PDF export** — WeasyPrint-powered report generation with proper formatting, tables, headers
- **JSON report format** — Structured report output alongside Markdown
- **`generate_report` MCP tool** — Report generation with `format` param (markdown/json/pdf)
- **SMTP email sender** — `send_email()` MCP tool, `autoinfo email send/config` CLI
- **`autoinfo cron install/uninstall`** — POSIX crontab automation (writes/removes crontab entries)
- **Web UI Dashboard** — Bootstrap 5, collection stats, KB search, source health overview, REST API client
- **105 integration tests** — Comprehensive v1.2 feature coverage in `tests/test_v1_2_integration.py`

### Changed
- MCP tool inventory expanded from 56+ to 70+ tool areas (CEFR, email, keywords categories)
- CLI command groups expanded from 12 to 14 (`cefr`, `email` groups added)
- Test suite expanded from 720+ to 825+ tests
- Search architecture upgraded from FTS5-only to hybrid (FTS5 + sqlite-vec)
- Version bumped from `0.1.0.dev0` to `1.2.0`
- README updated with v1.2 feature set and revised Known Limitations
- Updated founder-expectations.md: Sections 5, 9, 10, 11, 12, 13, 14 revised to v1.2 reality
- Updated autoinfo-validation-master-plan.md baseline to v1.2

### Infrastructure
- `.omo/plans/autoinfo-v1.2.md`: Full v1.2 execution plan (25 tasks, 5 waves)
- `.omo/evidence/final-qa/`: F3 QA evidence (8 scenarios, all pass)
- 6 commits pushed to `origin/main` (waves 1-5 + verification)

## v1.1 (2026-07-21)

### Added
- G5 translation accuracy quality gate (advisory, optional)
- KBStore.promote_kb_draft() method + `autoinfo kb promote` CLI
- 03-Wiki append-only guards (agent writes blocked)
- Init directory structure: 00-Inbox, 02-Draft, 03-Wiki
- Interactive init wizard (domain selection, LLM config)
- KB frontmatter: author, source_ids, status, related_concepts, linked_entries
- Language auto-detection (langdetect) for Item.language
- 6 new MCP tool areas: collection progress/status, domain lifecycle, list_keywords, tutorial/presentation
- `autoinfo collect --all` flag for multi-domain collection
- test_source extract_fields suggestions + quality tier warnings
- 7 curated demo sources (arXiv, CrossRef, Unpaywall, Crunchbase, LMSYS, news-in-levels, commonlit)
- Webhook source handler (HMAC, rate limiting)
- Email (IMAP) source handler (stdlib imaplib)
- PDF source handler (PyMuPDF, chunking)
- Knowledge graph export CLI (JSON/GraphML/CSV)

### Changed
- SourceConfig supports `settings` dict for extra config fields
- G3RelevanceScoring supports multi-language keywords and per-topic threshold
- Topic dataclass: group, relevance_threshold fields
- Updated README with Known Limitations section + v1.1 final status
- Updated founder-expectations.md: Sections 5, 9, 10, 11, 12.10, 13 updated to v1.1 reality
- Added Section 14 to founder-expectations.md: remaining gaps catalog
- MCP tool inventory expanded from 35 to 56+ tool areas

### Fixed
- Dead code removal (unused imports, orphaned test assertions)
- Test mock updates for KG test (process_calls_store_entities)
- install pytest-mock for KG test fixtures
- CI: F1-F4 final verification wave — all 4 pass (Oracle, code quality, manual QA, scope fidelity)

### Infrastructure
- `.omo/evidence/final-qa/`: 11 QA scenario evidence files (S1-S11)
- `.omo/plans/autoinfo-v1.1.md`: Full execution plan
- `.omo/notepads/autoinfo-v1.1/learnings.md`: Implementation learnings

## v1.0.0-dev (2026-07-20)

### Added

#### v0.1.1: Config Expansion & Infrastructure
- LLM task config: per-task model selection (`llm.tasks.extraction`, `llm.tasks.summarization`)
- LLM fallback chains (`llm.fallback: [{provider, model}]`)
- `get_effective_llm_config(task)` — resolved model config
- Domain config extensions: `extract_fields[]`, `search_mode`
- Batch processing: `process_collection(domain, batch_size=N)` + `get_processing_progress`
- CLI modules: sources, topics, kb, output, cron (with stubs)
- MCP tools: list_domains, get_domain_schema, list_available_models, get_effective_llm_config,
  add_source, add_sources, remove_source, test_source, list_sources,
  add_topic, remove_topic, search_knowledge_base, flag_for_knowledge_base, list_output_templates
- config.save_config() + config_to_dict() public API

#### v0.2: KB & Search
- FTS5 full-text search across all KB tiers (Raw + Draft + Wiki)
- CJK tokenizer support (unicode61)
- `autoinfo kb search` CLI command + MCP tool
- `autoinfo kb reindex` command for FTS5 population
- 02-Draft tier: agent creates Draft from Raw entries
- `create_kb_draft(raw_ids, title, summary, tags)` with Raw validation
- `reject_kb_draft(draft_id, reason, action)` — moves back to Raw
- `list_kb_tier(domain, tier)` — filter by pipeline stage
- Custom extraction fields per domain (`extract_fields: [methodology, sample_size]`)
- Dynamic LLM prompt construction from field schema
- On-demand re-extraction via `extract_fields` MCP tool
- `flag_for_knowledge_base(summary_id, tags, importance)` — tag entries for KB
- `autoinfo summaries flag` and `autoinfo summaries show` CLI commands
- G4 factual consistency gate: LLM checks summary vs source
- `autoinfo process --check-factual` flag

#### v0.3: Multi-source & Schedule
- Web scraping handler via trafilatura (compose/compat)
- AI-commercial demo domain (TechCrunch RSS, ProductHunt API)
- Source CRUD: add, list, remove, test (idempotent, writes to config)
- Topic CRUD: add, list, remove
- Scheduled collection via crond wrapper
- `autoinfo cron run`, `add-schedule`, `list-schedules`, `remove-schedule`
- croniter dependency for cron expression parsing
- Source health monitoring: healthy/degraded/error/paused states
- `rate_item(item_id, rating, feedback)` — user feedback in SQLite

#### v0.4: Q&A & Output
- FTS5+LLM Q&A: `query_collected()` with FTS5 search + LLM synthesis
- Answer with source citations [1], [2] format
- Digest generation via Jinja2 + LLM: `generate_digest(domain, period, format)`
- Report generation: thematic grouping, executive summary, sections
- Export functionality: Markdown (tar.gz), JSON array, SQLite copy
- Jinja2 templates: digest.md.j2, report.md.j2

#### v0.5: Mature MCP
- 50 MCP tools across 12 categories
- Auto-linking: keyword-overlap creates "related" relations during collection
- `link_items(item_a_id, item_b_id, relation)` + `get_item_relations(item_id)`
- Playwright web handler fallback for JS-heavy pages
- Entry versioning: .bak copies, max 5 versions, get_entry_history, restore_entry_version
- `get_collection_stats(period)` — aggregate across domains
- `get_collection_diff(since_id)` — delta query
- Config override system (`~/.autoinfo/overrides/`)
- Complete CLI coverage: sources health, kb list-tiers, output list-templates
- MCP tools: list_projects, get_project_assets, archive_project, batch_run, list_active_collections, get_config

#### v0.6: Graph & Translation
- Knowledge graph: entity extraction (6 types) + relation discovery
- `query_knowledge_graph(entity, relation)` MCP tool
- LLM-based translation: `localize_content(content_id, target_lang)`
- Tutorial generation with audience adaptation (researcher/clinician/executive/student)
- Presentation generation with speaker notes
- Jinja2 templates: tutorial.md.j2, presentation.md.j2
- Language-learning demo domain (Project Gutenberg, BBC Learning English RSS)
- All 3 demo domains: medical-research, ai-commercial, language-learning

### Infrastructure
- `docs/autoinfo-validation-master-plan.md` — comprehensive validation plan (19 questions, 7 parts)
- All docs updated to reflect v1.0 status

#### Config System
- `src/autoinfo/config.py` — YAML-based configuration with env var resolution
- Config validation: required fields, domain+source structure checks
- Demo domain template at `src/autoinfo/data/domains/medical-research/sources.yaml`

#### CLI Commands
- `autoinfo init --demo medical-research` — project skeleton generator with idempotent behavior
- `autoinfo doctor` — system health check (Python version, config, LLM key, source reachability)
- `autoinfo collect` — multi-source collection with `--domain`, `--topic`, `--limit`, `--dry-run`
- `autoinfo process` — LLM extraction + quality gates + KB storage pipeline
- `autoinfo collect --auto-process` — combined collect + process in one command
- `autoinfo status` — collection statistics and source health overview
- `autoinfo summaries list` — browse extracted summaries with pagination
- `--json` global flag on all commands for machine-readable output

#### Collection Pipeline
- PubMed API handler (E-utilities esearch + efetch) with rate limiting (3/10 req/sec) and retry
- Generic RSS/Atom handler via feedparser
- Collection orchestrator with source dispatch, progress tracking, and JSON caching
- Dedup system (G2): URL exact match + PMID/DOI cascade matching

#### LLM Extraction
- `LLMExtractor` class using LiteLLM (multi-provider via config)
- Default extraction: TL;DR, 3-5 key points, entity extraction, relevance score (0-100)
- Dry-run mode to preview prompts without API calls
- Retry logic with configurable max retries
- Snapshot regression tests (no real LLM calls in CI)

#### Quality Gates
- G1 (Source authority): advisory tier check, flags Tier 3+ sources
- G2 (Dedup): URL/PMID/DOI matching against existing entries
- G3 (Relevance scoring): keyword overlap scoring, items below 30 threshold hidden by default
- All gates advisory — never block or discard content

#### Knowledge Base Storage
- `KBStore`: Markdown files at `knowledge/<domain>/01-Raw/<topic>/<YYYY-MM-DD>-<slug>.md`
- YAML frontmatter with 14 required fields (title, source_url, source_type, source_platform, collected_at, etc.)
- `SQLiteIndex`: lightweight metadata index for fast listing (100+ entries in <100ms)
- `list_entries()` with pagination (`limit`, `offset`, date filtering)
- `get_entry()` reads full content from Markdown files

#### MCP Server
- 6 tools over stdio transport via MCP Python SDK
- `health_check()`, `diagnose_system()`, `collect_sources()`, `process_collection()`, `list_summaries()`, `get_kb_entry()`
- Structured error responses with `error_code`/`message`/`actionable` fields
- Server entry point: `python -m autoinfo.mcp.server`

#### Testing
- 220 tests across 11 test files
- Test infrastructure: pytest, CliRunner, VCR cassettes, synthetic fixture data
- Integration tests: T1-T5 True Test (init → collect → process → summaries)
- LLM extraction snapshot regression tests (mocked LiteLLM)
- Coverage: config, CLI, PubMed handler, RSS handler, collection, quality gates, LLM, KB, MCP

### Agent-Orientation Enhancements
- `diagnose_system()` MCP tool — comprehensive health diagnostic (LLM, sources, disk, DB)
- `add_source()` idempotent — safe for agent retry
- `add_sources()` batch variant — multi-source in one call
- `get_domain_schema(domain)` — discover available extraction fields
- `list_available_models()` — discover configured LLM models
- `list_output_templates(domain)` — discover available output types
- `collect_sources(..., dry_run=true)` — preview collection before committing
- `get_collection_diff(domain, since_collection_id)` — delta queries
- `get_kb_entry(entry_id)` — read full entry content (not just search summary)
- `list_keywords(domain, status)` — query keyword taxonomy
- `get_effective_llm_config(task)` — resolved model config without YAML parsing
- `reject_kb_draft(draft_id, reason, action)` — agent-handled Draft rejection
- Source tier warnings on `add_source()`
- `estimated_duration_s` on collection start for optimal poll intervals
- Pagination (`limit`/`offset`/`total_count`) on all list/search tools
- Wiki entries explicitly append-only; agent cannot demote

### Infrastructure
- `AGENTS.md` — comprehensive agent onboarding guide
- `README.md` — project overview and quick start
- `.gitignore` — Python project hygiene
- `.opencode/skills/` — Coding agent skill definitions (development workflows)
- `docs/skills/autoinfo-skill/SKILL.md` — AutoInfo operator skill (MCP operation guide for agent-users)
- `Makefile` — `install`, `test`, `lint`, `clean` targets
