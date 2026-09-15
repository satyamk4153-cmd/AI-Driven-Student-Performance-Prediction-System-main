# Ethical Considerations & Algorithmic Governance

## 1. Foundational Governance Philosophy

EduPredict is grounded in the foundational principle that **predictive algorithms must serve as advisory instruments for educators, never autonomous deciders or punitive gatekeepers**. Academic decisions that affect a student's standing, scholarship eligibility, or course progression must always involve human oversight.

---

## 2. Demographic Neutrality & Bias Prevention

1. **Exclusion of Protected Attributes**:
   - The feature schema explicitly omits race, ethnicity, gender, socioeconomic status, postal code, age, and disability status.
   - Predictions are derived solely from behavioral engagement and academic indicators (e.g. attendance percentage, assignment submission timeliness, internal assessment scores, self-reported study hours).
2. **Mitigation of Proxy Bias**:
   - Variables that correlate strongly with socioeconomic proxies are either avoided or balanced with engagement trend indicators.
   - For example, rather than relying strictly on raw historical scores, the model incorporates `performance_trend` (linear slope over time) and `attendance_trend` to capture positive trajectory changes.

---

## 3. Transparency & Conformal Uncertainty

1. **Honest Uncertainty Communication**:
   - Predictive models inherently involve uncertainty. EduPredict communicates uncertainty transparently via **Conformal Residual Quantiles**, displaying a coverage interval ($\pm 5.4$ points at $90\%$ confidence) rather than misleading single-point certainty.
2. **Local Feature Attribution**:
   - Every individual prediction is paired with SHAP attributions explaining which engagement factors positively or negatively influenced the model's projection.
3. **Non-Stigmatizing Academic Language**:
   - Automated explanations use associative, non-fatalistic language (e.g. *"Lower quiz average is associated with a lower projected score"*, rather than deterministic or judgmental phrasing).

---

## 4. Institutional Accountability & FERPA Alignment

1. **Least-Privilege Scoping**:
   - Students can only view their own records.
   - Faculty can only view students enrolled in their assigned course sections.
   - Bulk institutional rosters and model deployment controls are restricted to verified academic administrators.
2. **Tamper-Evident Auditability**:
   - All access attempts, model modifications, and intervention notes are recorded in an append-only, SHA-256 hash-chained audit log to maintain institutional compliance and accountability.
3. **Intervention Efficacy Tracking**:
   - Advising teams record interventions and monitor subsequent student performance to continuously validate whether institutional interventions are beneficial and free from disparate impact.
