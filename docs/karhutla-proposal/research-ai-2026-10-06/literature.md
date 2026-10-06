# References for the AI-agent part of "ASEAN Fire and Haze Early Warning"

Checked 6 October 2026. I checked every entry against the source named under "Checked on". I copied quotes exactly from the source named with each quote. The only changes are hyphens split across line ends, which I rejoined, and typographic hyphens and apostrophes, which I replaced with plain ones.

Every DOI below resolved at doi.org (HTTP 302 to the correct publisher) on 6 October 2026. Several publisher sites returned a bot check ("Just a moment...", HTTP 403) and I did not try to get past them: ACM Digital Library, NEJM AI, ScienceDirect, Wiley, SAGE, Oxford Academic and AMS journals. For those papers the details come from Crossref plus the other record named in each entry. Where there was a choice, I cite the peer-reviewed version.

---

## 1. LLM-based agents for wildfire or natural-hazard information

**1a.** Xie, Y., Jiang, B., Mallick, T., Bergerson, J., Hutchison, J. K., Verner, D. R., Branham, J., Alexander, M. R., Ross, R. B., Feng, Y., Levy, L.-A., Su, W. J., & Taylor, C. J. (2025). MARSHA: Multi-agent RAG system for hazard adaptation. *npj Climate Action, 4*, Article 70. https://doi.org/10.1038/s44168-025-00254-1

- **Version:** Peer-reviewed and open access. This is the published version of the WildfireGPT multi-agent preprint (arXiv:2504.17200), with the same 13 authors and nearly the same abstract. The earlier single-agent WildfireGPT preprint is arXiv:2402.07877.
- **Finding:** WildfireGPT runs on GPT-4 Turbo with three agents (user profile, planning and analyst) that pull climate projections, observations and scientific literature. In ten case studies with domain experts it beat ChatClimate and Perplexity AI at retrieving location-specific data, succeeding on 9 of 10 prompts against 7 of 10 and 5 of 10.
- **Quote (abstract):** "Evaluation across ten expert-led case studies demonstrates that WildfireGPT significantly outperforms existing LLM-based solutions for decision support."
- **Also in the full text (useful for topic 4):** Experts scored each answer for relevance, entailment and accessibility. A GPT-4 "judge" agreed with them only moderately: "Agreement rates varied: relevance (62.99%), entailment (75.00%), and accessibility (66.67%)."
- **Checked on:** nature.com article page (full text) and Crossref.
- **Limits:** The experts came from Argonne's Environmental Science and Decision and Infrastructure Sciences divisions, where 7 of the 13 authors work, so the test was not independent. Ten case studies is a small sample.

**1b.** Ramesh, M., Sun, Z., Li, Y., Zhang, L., Annam, S. K., Fang, H., & Tong, D. (2025). Assessing WildfireGPT: A comparative analysis of AI models for quantitative wildfire spread prediction. *Natural Hazards, 121*(11), 13117–13130. https://doi.org/10.1007/s11069-025-07344-7

- **Version:** Peer-reviewed. I found no preprint.
- **Finding:** The authors gave WildfireGPT and a TabNet model trained on NASA data the same inputs (vapour pressure deficit, temperature, pressure and Fire Weather Index). WildfireGPT's numerical forecasts of fire radiative power were unreliable and TabNet's were close, so the authors conclude that forecasting needs models built for the task.
- **Quote (abstract):** "RAG (retrieval-augmented generation) and LLM (large language model)-based chatbots like WildfireGPT have unreliable performance on quantitative FRP forecasting with the same input data as prompts."
- **Checked on:** Springer article page and Crossref.
- **Limits:** WildfireGPT was not built to make numerical forecasts, so this tests it on a job it was not designed for. The paper reports mean absolute errors of 0.055 for TabNet and 14.849 for WildfireGPT. I did not check whether both are on the same scale, so don't quote those numbers without checking.

**1c (optional background, not an evaluated system).** Debnath, R., Shafran, A., & Waichman, I. (2026). Mitigation of the coordination crisis in wildfire management using a multi-agent AI system. *Communications Earth & Environment, 7*, Article 687. https://doi.org/10.1038/s43247-026-03962-6

- **Version:** Peer-reviewed Perspective. It makes an argument and proposes a framework; it does not build or test a system.
- **Finding:** The authors argue that multi-agent AI could reduce coordination failures between agencies in wildfire suppression. They propose a governance framework built on aligned incentives, accountability and cross-agency collaboration.
- **Quote (abstract):** "we propose a comprehensive governance framework designed to successfully employ multi-agent AI systems for disaster management."
- **Checked on:** nature.com article page (article type "Perspective") and Crossref.

## 2. Recent reviews of LLMs in disaster management

**2a.** Lei, Z., Dong, Y., Li, W., Ding, R., Wang, Q. R., & Li, J. (2025). Harnessing large language models for disaster management: A survey. In W. Che, J. Nabende, E. Shutova, & M. T. Pilehvar (Eds.), *Findings of the Association for Computational Linguistics: ACL 2025* (pp. 14528–14551). Association for Computational Linguistics. https://doi.org/10.18653/v1/2025.findings-acl.750

- **Version:** Peer-reviewed (Findings of ACL 2025). Preprint: arXiv:2501.06932.
- **Finding:** Across the four disaster phases, most LLM work is on disaster response. The authors name hallucination as a key risk and suggest retrieval from external knowledge bases, domain-specific training and uncertainty estimation to reduce it.
- **Quote (p. 14535):** "(Encoder-)decoder LLMs are prone to hallucination, generating factually inaccurate outputs that pose serious risks in disaster contexts, such as false evacuation routes, resource misallocation, and potential loss of lives."
- **Checked on:** ACL Anthology page and PDF, and Crossref.

**2b.** Xu, F., Ma, J., Li, N., & Cheng, J. C. P. (2025). Large language model applications in disaster management: An interdisciplinary review. *International Journal of Disaster Risk Reduction, 127*, Article 105642. https://doi.org/10.1016/j.ijdrr.2025.105642

- **Version:** Peer-reviewed.
- **Finding:** A review of 70 LLM studies found three gaps: little work outside the response phase, weak links across stakeholder groups, and situational data rarely turned into actionable insight. It proposes checking information against multiple sources and having agents collaborate.
- **Quote (abstract):** "reveals three critical gaps in current disaster management solutions: limited advancement beyond disaster response to include preparedness, recovery, and mitigation phases; insufficient integration across diverse stakeholder groups and available resources; and inadequate transformation of situation awareness data into actionable insights"
- **Checked on:** Crossref for title, authors, volume and article number. ScienceDirect returned a bot check, so I checked the quote against OpenAlex's copy of the publisher abstract, not the publisher page. **Open the article in a browser and confirm the quote before submission.**

## 3. Multi-agent debate and multiple LLM reviewers

**3a.** Du, Y., Li, S., Torralba, A., Tenenbaum, J. B., & Mordatch, I. (2024). Improving factuality and reasoning in language models through multiagent debate. In R. Salakhutdinov, Z. Kolter, K. Heller, A. Weller, N. Oliver, J. Scarlett, & F. Berkenkamp (Eds.), *Proceedings of the 41st International Conference on Machine Learning* (Vol. 235, pp. 11733–11763). PMLR. https://proceedings.mlr.press/v235/du24e.html

- **Version:** Peer-reviewed (ICML 2024). It has no DOI. Preprint: arXiv:2305.14325.
- **Finding:** Several copies of a language model each proposed an answer, then critiqued one another's answers over several rounds. This improved maths and strategic reasoning and reduced factual errors and hallucinations.
- **Quote (abstract):** "We also demonstrate that our approach improves the factual validity of generated content, reducing fallacious answers and hallucinations that contemporary models are prone to."
- **Checked on:** PMLR proceedings page and BibTeX, and arXiv.

**3b.** Chan, C.-M., Chen, W., Su, Y., Yu, J., Xue, W., Zhang, S., Fu, J., & Liu, Z. (2024). ChatEval: Towards better LLM-based evaluators through multi-agent debate. In B. Kim, Y. Yue, S. Chaudhuri, K. Fragkiadaki, M. Khan, & Y. Sun (Eds.), *International Conference on Learning Representations* (Vol. 2024, pp. 9079–9093). https://proceedings.iclr.cc/paper_files/paper/2024/hash/25cc3adf8c85f7c70989cb8a97a691a7-Abstract-Conference.html

- **Version:** Peer-reviewed (ICLR 2024 poster; OpenReview https://openreview.net/forum?id=FQepisCUWu). It has no DOI. The preprint (arXiv:2308.07201) has an older abstract without the quote below, so cite the ICLR version.
- **Finding:** A team of LLM "referees" that debated before scoring agreed with human judges better than single-model evaluators did. Giving each referee a different role was essential, because identical roles made performance worse.
- **Quote (abstract):** "we find that the diverse role prompts (different personas) are essential in the multi-agent debate process; that is, utilizing the same role description in the prompts can lead to a degradation in performance."
- **Checked on:** ICLR proceedings page and BibTeX, and the OpenReview record (venue "ICLR 2024 poster").

**3c (optional caveat).** Smit, A. P., Grinsztajn, N., Duckworth, P., Barrett, T. D., & Pretorius, A. (2024). Should we be going MAD? A look at multi-agent debate strategies for LLMs. In R. Salakhutdinov, Z. Kolter, K. Heller, A. Weller, N. Oliver, J. Scarlett, & F. Berkenkamp (Eds.), *Proceedings of the 41st International Conference on Machine Learning* (Vol. 235, pp. 45883–45905). PMLR. https://proceedings.mlr.press/v235/smit24a.html

- **Version:** Peer-reviewed (ICML 2024). Preprint: arXiv:2311.17371, which lists Duckworth before Grinsztajn. I used the PMLR author order.
- **Finding:** On benchmarks, multi-agent debate did not reliably beat simpler methods such as self-consistency and ensembling. It did better once its settings were tuned, for example how readily the agents agree.
- **Quote (abstract):** "we find that multi-agent debating systems, in their current form, do not reliably outperform other proposed prompting strategies, such as self-consistency and ensembling using multiple reasoning paths."
- **Checked on:** PMLR proceedings page and the volume 235 index.

## 4. LLM feedback on research papers compared with human reviewers

**4a.** Liang, W., Zhang, Y., Cao, H., Wang, B., Ding, D. Y., Yang, X., Vodrahalli, K., He, S., Smith, D. S., Yin, Y., McFarland, D. A., & Zou, J. (2024). Can large language models provide useful feedback on research papers? A large-scale empirical analysis. *NEJM AI, 1*(8), Article AIoa2400196. https://doi.org/10.1056/AIoa2400196

- **Version:** Peer-reviewed. The preprint (arXiv:2310.01783) has the same overlap figures but different abstract wording, so quote the NEJM AI version.
- **Finding:** GPT-4's comments on 3,096 Nature-family papers and 1,709 ICLR papers overlapped with human reviewers' points about as much as two human reviewers overlapped with each other. In a user study, 57.4% of 308 researchers found the feedback helpful or very helpful.
- **Quote (abstract, Results):** "The overlap in the points raised by GPT-4 and by human reviewers (average overlap of 30.85% for Nature journals and 39.23% for ICLR) is comparable with the overlap between two human reviewers (average overlap of 28.58% for Nature journals and 35.25% for ICLR)."
- **Also in the text (p. 8):** "Conversely, the LLM is 10.69 times less likely to comment on novelty than humans are."
- **Checked on:** Crossref, and the published NEJM AI PDF held in the NSF Public Access Repository (https://par.nsf.gov/biblio/10617069; header "NEJM AI 2024; 1 (8)", published 17 July 2024). ai.nejm.org returned a bot check.

**4b.** Zhou, R., Chen, L., & Yu, K. (2024). Is LLM a reliable reviewer? A comprehensive evaluation of LLM on automatic paper reviewing tasks. In N. Calzolari, M.-Y. Kan, V. Hoste, A. Lenci, S. Sakti, & N. Xue (Eds.), *Proceedings of the 2024 Joint International Conference on Computational Linguistics, Language Resources and Evaluation (LREC-COLING 2024)* (pp. 9340–9351). ELRA and ICCL. https://doi.org/10.63317/48d359hjdvog

- **Version:** Peer-reviewed. I found no preprint.
- **Finding:** GPT-3.5 and GPT-4 were tested as paper reviewers, including on 197 multiple-choice questions built from ICLR 2023 review and rebuttal threads. They were helpful but often wrong: they rarely got every option right and were weak at critical feedback.
- **Quote (abstract):** "Although it can give passable decisions (> 60% accuracy) on single options, completely correct answers are still rare (about 20%); models are still weak on long paper processing, zero-shot scoring, and giving critical feedback like human reviewers."
- **Checked on:** ACL Anthology page (https://aclanthology.org/2024.lrec-main.816/) and Crossref. The DOI is in Crossref and resolves to the ELRA proceedings page, but the ACL Anthology page shows no DOI. Either link can be cited.

## 5. Hallucination in large language models

**5a.** Huang, L., Yu, W., Ma, W., Zhong, W., Feng, Z., Wang, H., Chen, Q., Peng, W., Feng, X., Qin, B., & Liu, T. (2025). A survey on hallucination in large language models: Principles, taxonomy, challenges, and open questions. *ACM Transactions on Information Systems, 43*(2), 1–55. https://doi.org/10.1145/3703155

- **Version:** Peer-reviewed. Preprint: arXiv:2311.05232.
- **Finding:** LLMs readily produce fluent but false content. The survey reviews why this happens and how to detect and reduce it, including where retrieval augmentation still falls short.
- **Quote (abstract):** "LLMs are prone to hallucination, generating plausible yet nonfactual content." A second sentence supports the retrieval point: "Additionally, we delve into the current limitations faced by retrieval-augmented LLMs in combating hallucinations"
- **Checked on:** Crossref, which carries the abstract, and arXiv. ACM DL returned a bot check, so I could not verify ACM's article number. Pages 1–55 come from Crossref.

**5b.** Ji, Z., Lee, N., Frieske, R., Yu, T., Su, D., Xu, Y., Ishii, E., Bang, Y. J., Madotto, A., & Fung, P. (2023). Survey of hallucination in natural language generation. *ACM Computing Surveys, 55*(12), 1–38. https://doi.org/10.1145/3571730

- **Version:** Peer-reviewed. Preprint: arXiv:2202.03629. **Author list differs:** later arXiv versions (v7) list 13 authors, while the published ACM version lists the 10 above. Cite the 10.
- **Finding:** This is the most-cited survey of the problem. It finds that neural text generators produce unintended content in summarisation, dialogue, question answering, data-to-text and translation, and it reviews ways to measure and reduce this.
- **Quote (abstract):** "deep learning based generation is prone to hallucinate unintended text, which degrades the system performance and fails to meet user expectations in many real-world scenarios."
- **Checked on:** Crossref (abstract included) and arXiv. ACM DL returned a bot check, so I could not verify the article number.

## 6. Retrieval-augmented generation

**6a.** Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W.-t., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. In H. Larochelle, M. Ranzato, R. Hadsell, M. F. Balcan, & H. Lin (Eds.), *Advances in Neural Information Processing Systems* (Vol. 33, pp. 9459–9474). Curran Associates. https://proceedings.neurips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html

- **Version:** Peer-reviewed (NeurIPS 2020). It has no DOI. Preprint: arXiv:2005.11401.
- **Finding:** Pairing a text generator with a retriever over a document index set the state of the art on three open-domain question-answering tasks. It also made the generated text more specific and factual than the same model without retrieval, and the model's knowledge could be updated by replacing the index, with no retraining.
- **Quote (abstract):** "For language generation tasks, we find that RAG models generate more specific, diverse and factual language than a state-of-the-art parametric-only seq2seq baseline."
- **Also (Section 4.5, "Index hot-swapping"):** "This shows we can update RAG's world knowledge by simply replacing its non-parametric memory."
- **Checked on:** NeurIPS proceedings page, BibTeX and PDF, and arXiv.

**6b (the limit).** Magesh, V., Surani, F., Dahl, M., Suzgun, M., Manning, C. D., & Ho, D. E. (2025). Hallucination-free? Assessing the reliability of leading AI legal research tools. *Journal of Empirical Legal Studies, 22*(2), 216–242. https://doi.org/10.1111/jels.12413

- **Version:** Peer-reviewed. Preprint: arXiv:2405.20362.
- **Finding:** In a preregistered test, commercial legal research tools built on retrieval-augmented generation hallucinated less than GPT-4 but still did so 17–33% of the time. Retrieval reduces false answers but does not remove them.
- **Quote (abstract):** "While hallucinations are reduced relative to general-purpose chatbots (GPT-4), we find that the AI research tools made by LexisNexis (Lexis+ AI) and Thomson Reuters (Westlaw AI-Assisted Research and Ask Practical Law AI) each hallucinate between 17% and 33% of the time."
- **Checked on:** Crossref, which carries the publisher's abstract. The DOI resolves to Wiley, which returned a bot check.

## 7. Automation bias and complacency

**7a.** Parasuraman, R., & Manzey, D. H. (2010). Complacency and bias in human use of automation: An attentional integration. *Human Factors, 52*(3), 381–410. https://doi.org/10.1177/0018720810376055

- **Version:** Peer-reviewed.
- **Finding:** The review finds that people using an imperfect decision aid both miss problems it fails to flag and follow its wrong advice. This happens to novices and experts alike, and training or instructions do not prevent it.
- **Quote (abstract, Results):** "Automation bias occurs in both naive and expert participants, cannot be prevented by training or instructions, and can affect decision making in individuals as well as in teams."
- **Checked on:** Crossref and PubMed (PMID 21077562, via Europe PMC). The SAGE page returned a bot check.

**7b.** Goddard, K., Roudsari, A., & Wyatt, J. C. (2012). Automation bias: A systematic review of frequency, effect mediators, and mitigators. *Journal of the American Medical Informatics Association, 19*(1), 121–127. https://doi.org/10.1136/amiajnl-2011-000089

- **Version:** Peer-reviewed.
- **Finding:** A systematic review of 74 studies found that over-reliance on decision aids depends on experience, trust, workload, task complexity and time pressure. Training, holding users accountable, showing confidence levels and giving information rather than recommendations all reduced it.
- **Quote (abstract):** "Mitigators of AB included implementation factors such as training and emphasizing user accountability, and DSS design factors such as the position of advice on the screen, updated confidence levels attached to DSS output, and the provision of information versus recommendation."
- **Checked on:** Crossref and PubMed (PMID 21685142, via Europe PMC). The Oxford Academic page returned a bot check.
- **Limits:** Most of the studies are from healthcare.

## 8. False alarms and the "cry wolf" effect

**8a.** LeClerc, J., & Joslyn, S. (2015). The cry wolf effect and weather-related decision making. *Risk Analysis, 35*(3), 385–395. https://doi.org/10.1111/risa.12336

- **Version:** Peer-reviewed.
- **Finding:** Participants decided whether to salt roads using a forecast and a decision aid. Very high and very low false-alarm rates both led to worse decisions, a slight cut in false alarms made no significant difference, and adding a probability to the forecast improved both compliance and decisions.
- **Quote (abstract):** "Results suggest that very high and very low false alarm rates led to inferior decision making, but that lowering the false alarm rate slightly did not significantly affect compliance or decision quality. However, adding a probabilistic uncertainty estimate in the forecasts improved both compliance and decision quality."
- **Checked on:** Crossref, which carries the abstract. The Wiley page returned a bot check.

**8b.** Simmons, K. M., & Sutter, D. (2009). False alarms, tornado warnings, and tornado casualties. *Weather, Climate, and Society, 1*(1), 38–53. https://doi.org/10.1175/2009WCAS1005.1

- **Version:** Peer-reviewed.
- **Finding:** Across US tornadoes from 1986 to 2004, those that hit areas with higher false-alarm ratios killed and injured more people. A rise of one standard deviation in the false-alarm ratio raised expected deaths by 12–29%.
- **Quote (abstract):** "tornadoes that occur in an area with a higher false-alarm ratio kill and injure more people, everything else being constant."
- **Checked on:** Crossref, which carries the abstract. The AMS page returned 403.

**8c (optional counter-evidence).** Lim, J. R., Liu, B. F., & Egnoto, M. (2019). Cry wolf effect? Evaluating the impact of false alarms on public responses to tornado alerts in the southeastern United States. *Weather, Climate, and Society, 11*(3), 549–563. https://doi.org/10.1175/WCAS-D-18-0080.1

- **Version:** Peer-reviewed.
- **Finding:** Four surveys of 4,162 south-eastern US residents found that perceived false-alarm rates did not match actual county rates, and that actual county rates did not predict whether people sheltered.
- **Quote (abstract):** "Contrary to prior research, findings indicate that concerns about false alarm ratios generating a complacent public may be overblown."
- **Checked on:** Crossref, which carries the abstract.
- **Note:** The evidence on the public is mixed. Both 8b and 8c concern public warnings; 8a is closer to staff using a decision aid.

## 9. LLMs for Southeast Asian languages

**9a.** Nguyen, X.-P., Zhang, W., Li, X., Aljunied, M., Hu, Z., Shen, C., Chia, Y. K., Li, X., Wang, J., Tan, Q., Cheng, L., Chen, G., Deng, Y., Yang, S., Liu, C., Zhang, H., & Bing, L. (2024). SeaLLMs - Large language models for Southeast Asia. In Y. Cao, Y. Feng, & D. Xiong (Eds.), *Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (Volume 3: System Demonstrations)* (pp. 294–304). Association for Computational Linguistics. https://doi.org/10.18653/v1/2024.acl-demos.28

- **Version:** Peer-reviewed (ACL 2024 demo track). The preprint (arXiv:2312.00738) has slightly different abstract wording; I quote the ACL version.
- **Finding:** Models further trained for Southeast Asian languages beat comparable open models and clearly beat ChatGPT-3.5 in low-resource languages such as Lao and Khmer. In Vietnamese and Indonesian translation they only matched ChatGPT-3.5.
- **Quote (p. 299):** "SeaLLM-13B exhibits clear superiority over ChatGPT-3.5 in low-resource languages, such as Lao and Khmer, while maintaining comparable performance with ChatGPT-3.5 in most higher resource languages (e.g., Vietnamese and Indonesian)."
- **Checked on:** ACL Anthology page and PDF, and Crossref.

**9b.** Wang, B., Liu, Z., Huang, X., Jiao, F., Ding, Y., Aw, A., & Chen, N. (2024). SeaEval for multilingual foundation models: From cross-lingual alignment to cultural reasoning. In K. Duh, H. Gomez, & S. Bethard (Eds.), *Proceedings of the 2024 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies (Volume 1: Long Papers)* (pp. 370–390). Association for Computational Linguistics. https://doi.org/10.18653/v1/2024.naacl-long.22

- **Version:** Peer-reviewed (NAACL 2024). Preprint: arXiv:2309.04766. The ACL Anthology holds two versions; the quote comes from the current abstract.
- **Finding:** Multilingual models were asked the same factual questions in seven languages, including Indonesian and Vietnamese. Most gave inconsistent answers from one language to another, and none were equally capable across languages.
- **Quote (abstract):** "For questions rooted in factual, scientific, and commonsense knowledge, consistent responses are expected across multilingual queries that are semantically equivalent. Yet, most models surprisingly demonstrate inconsistent performance on these queries."
- **Checked on:** ACL Anthology page and PDF (the seven languages are listed in the text), and Crossref.
- **Limits for 9a and 9b:** Both tested 2023-era models (ChatGPT-3.5, GPT-4 and Llama-family models). Current models would need re-testing in Bahasa Indonesia and Vietnamese on the system's own questions.

## 10. Machine learning to check environmental sensor data

**10a.** Russo, S., Lürig, M., Hao, W., Matthews, B., & Villez, K. (2020). Active learning for anomaly detection in environmental data. *Environmental Modelling & Software, 134*, Article 104869. https://doi.org/10.1016/j.envsoft.2020.104869

- **Version:** Peer-reviewed. An accepted manuscript is at OSTI: https://www.osti.gov/biblio/1666000.
- **Finding:** The task was flagging bad readings from in-situ environmental sensors with supervised machine learning. Asking a domain expert to label only a selected subset of readings cut labelling time and cost while detecting anomalies as well, or nearly as well, as labelling everything.
- **Quote (abstract):** "We show that this reduces the time and costs associated to labelling while delivering the same or similar anomaly detection performances."
- **Checked on:** Crossref, the OSTI record and OpenAlex's copy of the publisher abstract, which are identical. ScienceDirect returned a bot check.

**10b.** Leigh, C., Alsibai, O., Hyndman, R. J., Kandanaarachchi, S., King, O. C., McGree, J. M., Neelamraju, C., Strauss, J., Talagala, P. D., Turner, R. D. R., Mengersen, K., & Peterson, E. E. (2019). A framework for automated anomaly detection in high frequency water-quality data from in situ sensors. *Science of the Total Environment, 664*, 885–898. https://doi.org/10.1016/j.scitotenv.2019.02.085

- **Version:** Peer-reviewed.
- **Finding:** For turbidity, conductivity and river-level sensors on rivers flowing to the Great Barrier Reef, no single method caught every kind of fault. Statistical methods caught spikes and level shifts and simple rules caught impossible and missing values, so the authors recommend combining methods to catch faults while keeping false flags low.
- **Quote (abstract):** "We therefore suggest that a combination of methods will provide optimal performance in terms of correct anomaly detection, whilst minimizing false detection rates."
- **Checked on:** Crossref and PubMed (PMID 30769312, via Europe PMC). ScienceDirect returned a bot check.

---

## Problems found during checking

- **No DOI failed to resolve,** and none of the details conflicted except as listed here.
- **Quote not seen on the publisher page:** for Xu et al. (2b), only OpenAlex's copy of the abstract could be read. For Liang et al. (4a), the quote was checked in the published PDF held by NSF PAR, not on ai.nejm.org.
- **Author list:** Ji et al. (5b) has 13 authors on arXiv but 10 in the published ACM version.
- **Author order:** Smit et al. (3c) differs between arXiv and PMLR; I used PMLR.
- **Abstract wording:** Liang et al. (4a), Chan et al. (3b) and Nguyen et al. (9a) word their abstracts differently in the arXiv and published versions; I quote the published versions.
- **Not verifiable:** ACM's article numbers for 5a and 5b, because of the bot check. I give Crossref page ranges instead.
- **DOI not shown on ACL Anthology:** Zhou et al. (4b) has its DOI in Crossref but not on the Anthology page.
