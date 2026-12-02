<!--
결과보고서용 초안(2026-11-30). 보고서 구성안:
  0 요약, 1 서론, 2 관련연구, 3 방법, 4 결과, 5 원인 분석, 6 자체 시스템 사례 → 논문 본문(THESIS_EN_DRAFT.md) 각 장을 그대로 쓴다.
  7 연구 과정과 방향 전환 → 이 파일.
  8 한계, 9 결론 → 논문 본문.
이 주석은 보고서에 넣지 않는다. 학교 양식이 있으면 그 목차의 "추진 과정·수행 내용" 항목에 이 장을 넣는다.
-->

# 7. Research Trajectory and Changes of Direction

This chapter describes how the project arrived at its final question. The project began as an attempt to build a profitable reinforcement-learning (RL) trading system and ended as an audit of whether published RL portfolio methods hold up when their own code is re-run. Each change of direction followed a specific result. For each stage, we state what we were trying to do, what we found, and what we changed in response.

## 7.1 Stage 1: Forecasting Korean equities

**Aim.** The first goal was to forecast the direction of Korean stock prices (KOSPI, about 780 stocks, daily data from 2020) with deep time-series models and to allocate a portfolio from those forecasts.

**Finding.** None of the forecasting models was meaningfully better than chance. Directional accuracy was about 51% for every backbone compared, including graph-based and pretrained time-series models, and frequency-domain and clustering features added little. An RL allocator built on these representations first lost heavily to equal weight. After defects in the data pipeline were corrected, it exceeded equal weight in most runs, but a portfolio that simply held the policy's average training-period weights performed almost as well.

**Change.** Two lessons carried forward. First, an apparent RL advantage can come from a fixed tilt rather than from period-by-period decisions. Second, an RL result needs a comparison with simple portfolios before it is interpreted. These experiments were run before we adopted pre-registration, so they serve only as motivation in this thesis.

## 7.2 Stage 2: A hierarchical RL system for cryptocurrencies

**Aim.** Minute-level Korean data and live order access were not available on our platform, so the project moved to cryptocurrencies, where historical and live data are accessible through a single exchange interface. The second goal was a hierarchical RL system for 44 cryptocurrency pairs rebalanced every 30 minutes. In this system, several sub-policies with different risk preferences are selected by a router, following the design of EarnHFT.

**Finding.** After several design iterations, the system reported a test Sharpe ratio of 2.60 against 0.26 for equal weight, and a version of it was deployed on a small live account. Three later checks changed how this result had to be read.
- Most of the selected policy's test result was reproduced by equal weight held along the policy's own exposure path.
- About two thirds of its test log growth came from the evaluation's initial holding: the evaluation started fully invested in equal weight, and the policy, which adjusted its weights slowly, inherited that position.
- In a later period not used for any design decision, evaluated once under criteria fixed in advance, its advantage over the same exposure was not maintained.

**Change.** These findings raised a broader question: if our own system's advantage came from evaluation choices and simple exposures, did the published RL portfolio methods we had built on have the same problem? The live deployment was kept for operational experience, but its account was too small to follow the policy's weights, so its results are not used as evidence.

## 7.3 Stage 3: From our own system to published methods

**Aim.** Before turning to published methods, we tried to turn what we had learned into general diagnostic tools.

**Finding.** One tool succeeded. A pre-registered study confirmed that the evaluation's initial holding matters for policies that adjust their weights slowly, and that it adds variance rather than a consistent bias. Two other tools failed their pre-specified calibration: a counterfactual decomposition of returns and a test for routers that collapse onto a single sub-policy. They are reported as failures and not used as evidence.

**Change.** We fixed a protocol, before running any code, to re-run the official code of published methods and to judge each paper against criteria set in advance. This protocol is described in Chapter 6. It recorded, for each paper, whether official code could be found, whether it ran, and whether the reported figures and claims were reproduced.

## 7.4 Stage 4: Reproduction, re-evaluation and code inspection

**Aim.** The fourth stage asked whether the reported figures and the claimed advantages over simple baselines could be obtained from the authors' own code.

**Finding.** The results are given in Chapters 6 and 7. In brief:
- Most papers in our main sample could not be attempted because no official code could be found.
- Of the twelve papers judged, two were reproduced, six partially reproduced and four not reproduced.
- Inspecting the code showed failures that the reported summary metrics did not reveal: environments that did not charge the configured transaction cost, training signals that did not respond to it, policies that had become fixed portfolios or were indistinguishable from their untrained initialization, and hard-coded rules.
- In our runs, neither of the two reproduced papers showed an advantage that could be attributed to learned decisions. One reached its reported level only with a hard-coded sales rule switched on, and untrained networks reached it as well; the path stored by its authors differs from ours within the sale windows, so this does not show how the reported value arose. The other depended, in our run, on two input files that the data loader misaligns by three trading days; retrained on date-aligned data, it did not reach the reported level.

**Change.** Each finding raised a narrower question, and each was answered under rules fixed before the computation. Examples are whether an advantage survives a common protocol with costs and several test periods, whether untrained policies reach the same level, and whether a misalignment found in one code base is present in others. An external review of the draft led to further checks that were also pre-registered: the composition of our sample against a defined literature population, untrained-policy comparisons for further code bases, and extension of the common protocol beyond a single method.

## 7.5 What the trajectory shows

The project's question changed three times: from forecasting, to building a profitable RL system, to auditing published RL methods. Each change was triggered by finding that an apparent success could be explained by something simpler than the method itself. Examples are a fixed allocation, an evaluation's starting position, a rule written into the environment, and a data artefact. The procedures adopted along the way were developed in response to these episodes: pre-registration of decision rules, comparison with simple portfolios under identical costs, untrained-policy and fixed-allocation baselines, and checking the data that code loads as well as the code itself. They are the main methodological contribution of the work. Each failure we found is evidence about a particular piece of code. The fact that such failures were found repeatedly, by checks that are cheap to run, is the reason we recommend those checks.
