[Back to D1 index](../index.html) | [ToC](../toc.html) | [Single page](../d1-single-page.html)

# References

Citations in this deliverable use author-year format (`[Author et al., Year]`).

## Primary literature

**[Berdoz et al., 2026]**  
Berdoz, A., Rugli, C., and Wattenhofer, R.  
*Can AI Agents Agree?*  
ETH Zürich. arXiv:2603.01213, 2026.

> Analysis of Byzantine consensus in LLM agent groups, showing that valid
> agreement fails even in benign settings and that the dominant failure mode
> is loss of liveness rather than convergence to a corrupted value. Cited in
> §5.3 for the BFT agreement qualifier distinction.

**[Beyer et al., 2016]**  
Beyer, B., Jones, C., Petoff, J., and Murphy, N. R. (eds.)  
*Site Reliability Engineering: How Google Runs Production Systems.*  
O'Reilly Media, 2016. ISBN 978-1-4919-2912-4.

> Primary reference for infrastructure-first reliability usage (uptime, fault
> recovery, delivery guarantees), contrasted with agent output reliability.
> Cited in §4.2.

**[Cemri et al., 2025]**  
Cemri, M., Pan, L., Yang, S., et al.  
*Why Do Multi-Agent LLM Systems Fail?*  
UC Berkeley. arXiv:2503.13657, 2025.

> Source of the Multi-Agent System Failure Taxonomy (MAST), identifying 14
> failure modes across system design, inter-agent misalignment, and task
> verification. Cited in §1.2, §1.5, and §8.2.

**[Jimenez et al., 2024]**  
Jimenez, C. E., Yang, J., Wettig, A., et al.  
*SWE-bench: Can Language Models Resolve Real-World GitHub Issues?*  
arXiv:2310.06770, 2024.

> Benchmark operationalising task accuracy via deterministic test-suite
> verification. Cited in §4.1.1.

**[Lamport et al., 1982]**  
Lamport, L., Shostak, R., and Pease, M.  
*The Byzantine Generals Problem.*  
ACM Transactions on Programming Languages and Systems, 4(3):382–401, July
1982.

> Foundational reference for distributed-systems BFT safety and liveness
> properties, contrasted with agent safety. Cited in §5.3.

**[Merrill et al., 2026]**  
Merrill, M. A., Shaw, A. G., Carlini, N., Li, B., et al.  
*Terminal-Bench: Benchmarking Agents on Hard, Realistic Tasks in Command Line
Interfaces.*  
arXiv:2601.11868, 2026.

> Benchmark operationalising accuracy through isolated environment automated
> verification. Cited in §4.1.1.

**[Rabanser et al., 2026]**  
Rabanser, S., Kapoor, S., Kirgis, P., Liu, K., Utpala, S., and Narayanan, A.  
*Towards a Science of AI Agent Reliability.*  
Princeton University. In *Proceedings of the 43rd International Conference on
Machine Learning (ICML)*, PMLR 306, 2026. Also arXiv:2602.16666.  
<https://hal.cs.princeton.edu/reliability/>

> Primary source for the four-dimension reliability decomposition
> (consistency, robustness, predictability, safety), the separate reporting
> of safety as a tail-risk constraint, and empirical evidence that
> reliability gains lag accuracy gains. Cited in §1.2, §1.5, §4.2, §4.3,
> §4.5, and §5.1–§5.4.

**[Wooldridge, 2009]**  
Wooldridge, M.  
*An Introduction to MultiAgent Systems.*  
Wiley, 2nd edition, 2009. ISBN 978-0-470-51946-2.

> Primary source for classical multi-agent systems terminology, including
> behavioural conformance and resilience. Cited in §4.2, §5.3.3, and §5.5.

**[Yao et al., 2024]**  
Yao, S., Shinn, N., Razavi, P., and Narasimhan, K.  
*$\tau$-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains.*  
arXiv:2406.12045, 2024.

> Primary reference for deterministic final-state accuracy validation and
> origin of the pass^k consistency metric. Cited in §4.1.1.

## Standards, taxonomies, and regulatory references

- **AAIF Agentic AI Taxonomy (`ws-taxonomy-landscape`):** Agentic AI
  Foundation cross-working-group universal terminology.
  <https://github.com/aaif/ws-taxonomy-landscape> (Cited in §1.1, §3.1, §4.1,
  §4.2, §6.2, §8.2, §8.3, §10.)
- **EU AI Act (Regulation (EU) 2024/1689):** Articles 3(8) (definition of
  "operator"), 12, 13, 15, 19, 26(6), and 86 (provider/deployer duties,
  declared accuracy levels, record-keeping, and affected-person rights).
  (Cited in §1.4, §6.3, §9.4, §11.3.)
- **GDPR (Regulation (EU) 2016/679):** Article 87 (processing of national
  identification numbers subject to Member State law). (Cited in §7.4.)
- **FINOS (Fintech Open Source Foundation):** Open financial data standards
  for legal-entity identification. <https://www.finos.org/> (Cited in §7.4.)
- **Open Banking Standards:** Standardised counterparty entity identifiers in
  European financial workflows. (Cited in §7.4.)
