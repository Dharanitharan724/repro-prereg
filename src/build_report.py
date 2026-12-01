"""Builds reports/Capstone_Report.pdf from reports/capstone_results.json and reports/figures/*.png"""
import json
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, PageBreak, Table, TableStyle, Image, KeepTogether)

ROOT = Path(__file__).resolve().parent.parent
R = json.loads((ROOT / "reports/capstone_results.json").read_text())
FIG = ROOT / "reports/figures"
GOLD, DARK = colors.HexColor("#b07d00"), colors.HexColor("#222222")

ss = getSampleStyleSheet()
body = ParagraphStyle("body", parent=ss["Normal"], fontName="Times-Roman", fontSize=11, leading=15.5, alignment=TA_JUSTIFY, spaceAfter=7)
h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=DARK, spaceBefore=12, spaceAfter=8, keepWithNext=1)
h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=12, leading=15, textColor=GOLD, spaceBefore=8, spaceAfter=5, keepWithNext=1)
cap = ParagraphStyle("cap", parent=body, fontName="Helvetica-Oblique", fontSize=9, leading=12, alignment=TA_CENTER, spaceAfter=10, textColor=colors.HexColor("#444444"))
title = ParagraphStyle("title", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=22, leading=27, textColor=DARK, spaceAfter=8)
sub = ParagraphStyle("sub", parent=body, fontName="Helvetica", fontSize=11, alignment=TA_CENTER, textColor=colors.HexColor("#555555"), spaceAfter=3)
bul = ParagraphStyle("bul", parent=body, leftIndent=16, bulletIndent=4, spaceAfter=4)
ref = ParagraphStyle("ref", parent=body, fontSize=10, leading=13.5, leftIndent=16, firstLineIndent=-16, alignment=0, spaceAfter=5)
cell = ParagraphStyle("cell", parent=body, fontName="Helvetica", fontSize=8.5, leading=10.5, alignment=0, spaceAfter=0)

P = lambda t, s=body: Paragraph(t, s)
B = lambda t: Paragraph(t, bul, bulletText="•")
tno = [0]; fno = [0]

def table(rows, widths, caption):
    tno[0] += 1
    data = [[Paragraph(str(c), cell) for c in r] for r in rows]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f3e3b5")), ("GRID", (0, 0), (-1, -1), .4, colors.HexColor("#999999")),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return KeepTogether([P(f"<b>Table {tno[0]}.</b> {caption}", cap), t, Spacer(1, 10)])

def figure(name, width_cm, caption):
    fno[0] += 1
    from PIL import Image as PI
    w, h = PI.open(FIG / name).size
    img = Image(str(FIG / name), width=width_cm * cm, height=width_cm * cm * h / w)
    return KeepTogether([img, P(f"<b>Figure {fno[0]}.</b> {caption}", cap)])

f3 = lambda x: f"{x:.3f}"
test = {(r["Scenario"], r["Model"]): r for r in R["test"]}
cv = {(r["Scenario"], r["Model"]): r for r in R["cv"]}
A, Bs = "A: no grades", "B: with G1, G2"
mods = ["Majority baseline", "Logistic regression", "Random forest", "Gradient boosting"]

def footer(c, d):
    c.saveState(); c.setFont("Helvetica", 8.5); c.setFillColor(colors.HexColor("#666666"))
    c.drawString(2.2 * cm, 1.3 * cm, "Early Identification of At-Risk Students · Data Science Research Capstone")
    c.drawRightString(A4[0] - 2.2 * cm, 1.3 * cm, f"Page {d.page}"); c.restoreState()

doc = BaseDocTemplate(str(ROOT / "reports/Capstone_Report.pdf"), pagesize=A4, leftMargin=2.2 * cm, rightMargin=2.2 * cm, topMargin=2.2 * cm, bottomMargin=2.2 * cm,
                      title="Early Identification of At-Risk Students: A Predictive Modelling Study", author="Dharanitharan D")
doc.addPageTemplates([PageTemplate("p", [Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")], onPage=footer)])
cvA = {m: cv[(A, m)] for m in mods}; tA = {m: test[(A, m)] for m in mods}; tB = {m: test[(Bs, m)] for m in mods}; cvB = {m: cv[(Bs, m)] for m in mods}
cmA, cmB = R["confusion"][A], R["confusion"][Bs]
impA, impB = R["importance"][A], R["importance"][Bs]
bestA, bestB = R["best"][A], R["best"][Bs]
s = []

# ---------- Title + abstract ----------
s += [Spacer(1, 1.2 * cm), P("Early Identification of At-Risk Students", title), P("A Predictive Modelling Study on Secondary-School Mathematics Performance", sub), Spacer(1, 6),
      P("Data Science Research Capstone &amp; Whitepaper", sub), P("RabTech Academy · Data Science Internship", sub), P("Author: Dharanitharan D · November 2026", sub), Spacer(1, 1 * cm)]
s += [P("Abstract", h1),
      P(f"Schools often learn that a student is failing only when marks are already published. This study asks how well a student's eventual pass or fail result in mathematics can be predicted at two points in time: "
        f"(A) before any marks exist, using only background and behavioural information, and (B) after the first two period grades (G1, G2) are available. Using the public UCI Student Performance data (n = {R['n']}; "
        f"{R['pass_rate']*100:.1f}% of students pass with a final grade G3 of at least 10), we compare a majority-class baseline, logistic regression, random forest and gradient boosting under five-fold cross-validation "
        f"and a stratified hold-out test set of {R['n_test']} students."),
      P(f"Without grades, no model is practically useful: cross-validated ROC AUC is {f3(cvA['Logistic regression']['CV AUC'])} to {f3(cvA['Gradient boosting']['CV AUC'])} and hold-out accuracy ({tA['Random forest']['Accuracy']:.3f} for the best model) barely exceeds the "
        f"majority baseline ({tA['Majority baseline']['Accuracy']:.3f}). With G1 and G2, performance rises sharply: cross-validated AUC reaches {f3(cvB['Gradient boosting']['CV AUC'])} and hold-out accuracy {tB['Gradient boosting']['Accuracy']:.3f}, with G2 alone "
        f"accounting for nearly all of the predictive signal. The practical implication is that schools should base early-warning systems on the first assessment results rather than on demographic or lifestyle data, and should use "
        f"background variables only to prioritise follow-up support, not to label students."),
      P("<b>Keywords:</b> educational data mining, student performance, classification, random forest, gradient boosting, early-warning systems.", body), PageBreak()]

# ---------- 1 Introduction ----------
s += [P("1. Introduction", h1),
      P("Failing a core subject such as mathematics is a strong predictor of later disengagement and early school leaving. Interventions such as tutoring, mentoring and parental contact are most effective when they start early, "
        "but schools have limited staff time and must decide whom to help first. A model that flags students likely to fail can help allocate that time, provided the flag arrives early enough to act on and is accurate enough to trust."),
      P("This capstone formulates that need as a supervised learning problem and evaluates it honestly. The central tension is that the most informative variables, previous grades, are available only after teaching is well under way, whereas "
        "variables known at enrolment (family background, study habits, absences, social factors) are available early but may be only weakly informative. We therefore examine both situations explicitly."),
      P("<b>Research question.</b> Using only background and behavioural information (no grades), how well can we predict whether a student will pass mathematics (G3 ≥ 10), and how much does adding the first-period grades (G1, G2) improve that prediction?"),
      P("<b>Hypotheses.</b>"),
      B("<b>H1:</b> Models that use only background and behavioural variables outperform a majority-class baseline on ROC AUC (AUC &gt; 0.5)."),
      B("<b>H2:</b> Adding G1 and G2 improves held-out AUC by a large margin (more than 0.15) over background variables alone."),
      B("<b>H3:</b> Nonlinear ensemble models (random forest, gradient boosting) outperform logistic regression in cross-validated AUC."),
      P("<b>Contributions.</b> (i) A fully reproducible pipeline with a fixed random seed and pinned environment; (ii) a two-scenario design that separates \"early warning\" from \"mid-term\" prediction; "
        "(iii) an evaluation that reports weak results as plainly as strong ones; and (iv) concrete business implications for how a school could use such a system.")]

# ---------- 2 Literature ----------
s += [P("2. Literature Background", h1),
      P("Educational data mining (EDM) applies statistical and machine-learning methods to data from educational settings. Romero and Ventura (2010) review the field and identify prediction of student performance as one of its "
        "central applications, alongside student modelling and recommendation. Within that line of work, the dataset used here comes from Cortez and Silva (2008), who modelled mathematics and Portuguese language grades in two "
        "Portuguese secondary schools with decision trees, random forests, neural networks and support vector machines. A central message of their study, and of many later studies on the same data, is that prediction accuracy is "
        "much higher when earlier period grades are included than when they are not."),
      P("Methodologically, three families of models are common for tabular problems of this size. Logistic regression is a transparent, well-understood baseline whose coefficients are interpretable (Hosmer, Lemeshow and Sturdivant, 2013). "
        "Random forests (Breiman, 2001) average many decorrelated decision trees and are robust to irrelevant features and mixed data types. Gradient boosting (Friedman, 2001) builds trees sequentially, each correcting the errors "
        "of the previous ones, and is often among the strongest methods on tabular data; Hastie, Tibshirani and Friedman (2009) give a detailed treatment of all three families and of model assessment."),
      P("For evaluation, accuracy alone can be misleading when classes are imbalanced, because a model that always predicts the majority class can look accurate. The ROC curve and the area under it (AUC) summarise how well a "
        "model ranks positives above negatives regardless of threshold (Fawcett, 2006), which is why AUC is used here as the primary metric together with precision, recall and F1."),
      P("This study adds little new methodology. Its contribution is a careful, reproducible, and transparent comparison framed around a decision a school actually faces: what can be known early, and how much can it be trusted?")]

# ---------- 3 Data ----------
s += [P("3. Data", h1),
      P(f"The data are the maths-course file (<font face='Courier'>student-mat.csv</font>) of the UCI Machine Learning Repository <i>Student Performance</i> dataset (Cortez and Silva, 2008). It contains {R['n']} students from two Portuguese secondary schools "
        f"and 33 original attributes covering demographics (age, sex, address), family background (parents' education and jobs, family size and relationship quality), study-related behaviour (weekly study time, past failures, "
        f"extra paid classes, school and family support), social factors (going out, alcohol consumption, romantic relationship, free time), health, absences, and three grades: G1 and G2 (first and second period) and G3 (final), each on a 0–20 scale. "
        f"There are no missing values."),
      P(f"<b>Target.</b> A binary variable <i>pass</i> is defined as G3 ≥ 10, which is the usual passing mark on the Portuguese 20-point scale. {R['pass_rate']*100:.1f}% of students pass, so a classifier that always predicts \"pass\" achieves that accuracy. "
        f"This majority baseline is the benchmark every model must beat."),
      P("<b>Exploration.</b> Figure 1 shows the distribution of G3, which has a spike at 0 (possibly students who did not complete the final assessment) and is otherwise roughly bell-shaped around 10 to 11. "
        "Past failures are strongly associated with failing again: the pass rate falls from 75.0% among students with no previous failures to 48.0% with one failure, and to 17.6% and 25.0% with two and three failures "
        "(the latter groups contain only 17 and 16 students).")]
s += [figure("fig_eda.png", 14.5, "Left: distribution of the final grade G3 with the pass line. Right: pass rate by number of past failures.")]
s += [P(f"<b>Feature sets.</b> Scenario A (early warning) uses the {R['n_features_A']} background and behavioural variables only. Scenario B (mid-term) adds G1 and G2, giving {R['n_features_B']} features. G3 is never used as a feature.")]

# ---------- 4 Methodology ----------
s += [P("4. Methodology", h1),
      P("<b>Split and validation.</b> The data are split once into 80% training (" + str(R['n_train']) + " students) and 20% test (" + str(R['n_test']) + " students), stratified on the pass indicator so that both parts keep the same pass rate. "
        "All model comparison and tuning decisions are made with five-fold stratified cross-validation inside the training set. The test set is used once, for final reporting."),
      P("<b>Preprocessing.</b> Numeric features are standardised (zero mean, unit variance) and categorical features are one-hot encoded. These steps are fitted inside each cross-validation fold through a scikit-learn pipeline, "
        "so no information leaks from validation or test data into training."),
      P("<b>Models.</b>"),
      B("<b>Majority baseline:</b> always predicts the most common training class."),
      B("<b>Logistic regression:</b> L2-regularised, C = 0.5, up to 2,000 iterations."),
      B("<b>Random forest:</b> 400 trees, minimum 3 samples per leaf."),
      B("<b>Gradient boosting:</b> 150 trees of depth 2, learning rate 0.05."),
      P("Hyperparameters were set to conservative, regularised values appropriate for a small dataset and were not tuned on the test set. A more extensive search is listed as future work."),
      P("<b>Metrics.</b> Accuracy, precision, recall, F1 and ROC AUC, with \"pass\" as the positive class. AUC is the primary metric because it does not depend on the decision threshold (fixed at 0.5 here) or on class balance. "
        "Feature importance is measured by permutation importance on the test set: the drop in AUC when one feature's values are randomly shuffled (30 repetitions)."),
      P("<b>Reproducibility.</b> A single seed (42) controls the split, cross-validation and model randomness. The full workflow is in <font face='Courier'>notebooks/06_capstone_modeling.ipynb</font>, the environment is pinned in "
        "<font face='Courier'>requirements.lock.txt</font>, and this report is generated from the saved results file by <font face='Courier'>src/build_report.py</font>.")]

# ---------- 5 Results ----------
rowsCV = [["Scenario", "Model", "CV accuracy", "CV F1", "CV AUC (± SD)"]]
for sc in (A, Bs):
    for m in mods:
        r = cv[(sc, m)]; rowsCV.append([sc, m, f3(r["CV accuracy"]), f3(r["CV F1"]), f"{f3(r['CV AUC'])} ± {r['CV AUC SD']:.3f}"])
rowsT = [["Scenario", "Model", "Accuracy", "Precision", "Recall", "F1", "AUC"]]
for sc in (A, Bs):
    for m in mods:
        r = test[(sc, m)]; rowsT.append([sc, m, f3(r["Accuracy"]), f3(r["Precision"]), f3(r["Recall"]), f3(r["F1"]), f3(r["AUC"])])
s += [P("5. Results", h1), P("5.1 Cross-validation on the training data", h2),
      P("Table 1 reports five-fold cross-validated performance. Without grades (Scenario A), the three real models reach an AUC of roughly 0.68 to 0.70 and an accuracy of 0.69 to 0.71, only slightly above the baseline accuracy of 0.671 "
        "and with fold-to-fold standard deviations of 0.04 to 0.07, so the differences between the three models are not meaningful. With G1 and G2 (Scenario B), cross-validated AUC jumps to 0.97 to 0.98 and accuracy to 0.91 to 0.94, "
        "and gradient boosting is best on every metric."),
      table(rowsCV, [3.0 * cm, 3.9 * cm, 2.6 * cm, 2.2 * cm, 3.4 * cm], "Five-fold cross-validation results on the training set (mean over folds; SD of AUC across folds)."),
      P("5.2 Hold-out test performance", h2),
      P(f"Table 2 gives the single final evaluation on the {R['n_test']} test students. In Scenario A the best-ranking model, {bestA.lower()}, reaches an AUC of {f3(tA[bestA]['AUC'])} and accuracy {f3(tA[bestA]['Accuracy'])}, compared with "
        f"{f3(tA['Majority baseline']['Accuracy'])} for the baseline. Its recall for passing students is high ({f3(tA[bestA]['Recall'])}), but only because it predicts \"pass\" for most students: the confusion matrix in Figure 3 shows that "
        f"it correctly identifies just {cmA[0][0]} of {cmA[0][0] + cmA[0][1]} failing students. In Scenario B, {bestB.lower()} reaches an AUC of {f3(tB[bestB]['AUC'])}, accuracy {f3(tB[bestB]['Accuracy'])} and F1 {f3(tB[bestB]['F1'])}, "
        f"and identifies {cmB[0][0]} of {cmB[0][0] + cmB[0][1]} failing students."),
      table(rowsT, [3.0 * cm, 3.6 * cm, 1.9 * cm, 1.9 * cm, 1.8 * cm, 1.6 * cm, 1.6 * cm], f"Hold-out test results (n = {R['n_test']}), decision threshold 0.5. 'Pass' is the positive class."),
      figure("fig_roc.png", 15.5, "ROC curves on the test set. Left: background variables only. Right: with G1 and G2."),
      figure("fig_confusion.png", 11.5, "Test-set confusion matrices of the best model in each scenario.")]
s += [P("5.3 What drives the predictions?", h2),
      P(f"Permutation importance (Figure 4) shows how little structure exists in Scenario A. The most important features, past failures ({impA['failures']:.3f} AUC drop), sex ({impA['sex']:.3f}) and school support ({impA['schoolsup']:.3f}), each shift AUC by only a few hundredths, "
        f"and many features are indistinguishable from noise. In Scenario B the picture is completely different: shuffling G2 reduces AUC by {impB['G2']:.3f}, about twenty times more than G1 ({impB['G1']:.3f}) and far more than every background feature, "
        f"each of which is below 0.005. Once the second-period grade is known, almost nothing else adds information."),
      figure("fig_importance.png", 15.5, "Permutation importance (drop in test AUC) for the best model in each scenario. Only the top eight features are shown.")]
s += [P("5.4 Hypotheses", h2),
      P(f"<b>H1 (supported, weakly).</b> Test AUC for the background-only models is {f3(tA['Logistic regression']['AUC'])} to {f3(tA['Random forest']['AUC'])} and cross-validated AUC about 0.68 to 0.70, above 0.5, "
        f"so the variables carry some signal. However, no background-only model beats the baseline on hold-out accuracy ({f3(tA['Majority baseline']['Accuracy'])}) except marginally, so the signal is too weak for practical use."),
      P(f"<b>H2 (supported).</b> Test AUC rises from {f3(tA[bestA]['AUC'])} to {f3(tB[bestB]['AUC'])}, an improvement of {tB[bestB]['AUC'] - tA[bestA]['AUC']:.2f}, far more than the 0.15 threshold."),
      P(f"<b>H3 (not supported).</b> In Scenario A, cross-validated AUC is 0.689 for logistic regression, 0.684 for random forest and 0.695 for gradient boosting, with standard deviations of 0.04 to 0.07, so the differences are within noise. "
        f"In Scenario B, ensembles are slightly ahead in cross-validation (0.975 and 0.984 against 0.972), but on the test set logistic regression ({f3(tB['Logistic regression']['AUC'])}) and gradient boosting ({f3(tB['Gradient boosting']['AUC'])}) are practically tied "
        f"and random forest is lower ({f3(tB['Random forest']['AUC'])}). The simpler, more interpretable model is therefore competitive.")]

# ---------- 6 Discussion + business ----------
s += [P("6. Discussion and Business Implications", h1),
      P("<b>Background variables alone do not identify at-risk students.</b> The finding is not that the models are poorly built; four different learners all land near the same weak performance. This suggests the information simply is not in the "
        "variables: two students with identical backgrounds can have very different outcomes because of effort, teaching quality and events that the data do not capture. Failing students are also the minority class, and the models, "
        "optimised implicitly for the majority, miss most of them."),
      P("<b>The first assessment results are the early warning.</b> G2 carries nearly all of the predictive signal. This agrees with the common-sense view that past performance predicts future performance, and with the pattern reported in the "
        "original study of this dataset. For a school, the implication is operational rather than technical: the system should be triggered when the first grades are recorded, not at enrolment."),
      P("<b>Recommended use in a school.</b>"),
      B("Flag students for support when a mid-term model (Scenario B) predicts a high chance of failing. In the test set it caught " + f"{cmB[0][0]} of {cmB[0][0] + cmB[0][1]} failing students, with {cmB[1][0]} passing students flagged unnecessarily."),
      B("Prefer a simple logistic model if staff must explain decisions; its test AUC is within 0.01 of the best model."),
      B("Choose the decision threshold from the cost of errors. A missed failing student is usually costlier than an unnecessary check-in, so a threshold below 0.5 for \"pass\" (that is, flagging earlier) is normally justified."),
      B("Use background variables such as past failures or school support only to prioritise who receives outreach first among flagged students, never as a standalone label, because they are weakly predictive and can encode unfair stereotypes."),
      P("<b>Fairness.</b> Sex and family-background variables appear among the top features of the background-only model. Using such variables to label students can reinforce existing disadvantages. "
        "Any deployment should check error rates separately by group and keep a human in the loop for every intervention decision."),
      P("<b>Estimated value.</b> The study does not measure the effect of an intervention, so no benefit can be claimed from the data. The model's role is limited to targeting: it can reduce the number of students a counsellor must review from the whole class to the flagged subset. "
        "Whether support actually improves pass rates would need a controlled follow-up.")]

# ---------- 7 Limitations ----------
s += [P("7. Limitations", h1),
      B(f"<b>Small test set.</b> With {R['n_test']} test students, each student is more than one percentage point of accuracy, and AUC estimates have wide uncertainty. Differences of a few hundredths between models should not be over-interpreted. The Scenario A \"best model\" was chosen by test AUC, which slightly flatters it; cross-validated results (Table 1) are the fairer comparison."),
      B("<b>Single split.</b> Results come from one train/test split; repeated cross-validation or a nested design would give tighter estimates."),
      B("<b>Limited tuning.</b> Hyperparameters were fixed to regularised defaults. A wider search could raise Scenario A slightly, though the importance analysis suggests the ceiling is low."),
      B("<b>Data age and scope.</b> The data come from two schools in one country and were collected years ago. Results may not transfer to other schools, subjects or education systems."),
      B("<b>Zero grades.</b> The spike at G3 = 0 may include students who left or did not sit the exam, which is a different mechanism from low achievement. It was kept as a fail, but a separate model for withdrawal might be more useful."),
      B("<b>Association only.</b> Feature importance describes what helps prediction, not causes. For example, school support may be given to students already struggling.")]

# ---------- 8 Conclusion ----------
s += [P("8. Conclusion", h1),
      P(f"Predicting whether a student passes mathematics from background and behavioural data alone is possible only marginally: cross-validated AUC is about 0.69 and the hold-out accuracy ({tA[bestA]['Accuracy']:.3f}) does not meaningfully beat the baseline ({tA['Majority baseline']['Accuracy']:.3f}). "
        f"Adding the first two period grades makes prediction accurate (test AUC {f3(tB[bestB]['AUC'])}, accuracy {f3(tB[bestB]['Accuracy'])}), almost entirely because of G2. The useful early-warning moment is therefore the first assessment, and "
        f"a simple, explainable model is almost as good as a complex one. The most valuable next steps are to test the approach on more schools and more recent data, to calibrate thresholds to the cost of missed students, "
        f"and to evaluate whether acting on the flags improves outcomes.")]

# ---------- References ----------
refs = ["Breiman, L. (2001). Random forests. <i>Machine Learning</i>, 45(1), 5–32.",
        "Cortez, P., and Silva, A. (2008). Using data mining to predict secondary school student performance. In <i>Proceedings of the 5th Future Business Technology Conference (FUBUTEC 2008)</i>, 5–12.",
        "Fawcett, T. (2006). An introduction to ROC analysis. <i>Pattern Recognition Letters</i>, 27(8), 861–874.",
        "Friedman, J. H. (2001). Greedy function approximation: a gradient boosting machine. <i>The Annals of Statistics</i>, 29(5), 1189–1232.",
        "Hastie, T., Tibshirani, R., and Friedman, J. (2009). <i>The Elements of Statistical Learning</i> (2nd ed.). Springer.",
        "Hosmer, D. W., Lemeshow, S., and Sturdivant, R. X. (2013). <i>Applied Logistic Regression</i> (3rd ed.). Wiley.",
        "Pedregosa, F., et al. (2011). Scikit-learn: machine learning in Python. <i>Journal of Machine Learning Research</i>, 12, 2825–2830.",
        "Romero, C., and Ventura, S. (2010). Educational data mining: a review of the state of the art. <i>IEEE Transactions on Systems, Man, and Cybernetics, Part C</i>, 40(6), 601–618.",
        "UCI Machine Learning Repository. <i>Student Performance</i> dataset. https://archive.ics.uci.edu/dataset/320/student+performance"]
s += [P("References", h1)] + [P(r, ref) for r in refs]
s += [P("Appendix: Reproducing this study", h1),
      P("(1) Create a Python 3.12 environment and install <font face='Courier'>requirements.lock.txt</font>. (2) Place <font face='Courier'>student-mat.csv</font> in <font face='Courier'>data/raw/</font>. "
        "(3) Run <font face='Courier'>notebooks/06_capstone_modeling.ipynb</font> top to bottom; it writes <font face='Courier'>reports/capstone_results.json</font> and the figures. "
        "(4) Run <font face='Courier'>python src/build_report.py</font> to regenerate this PDF.", body)]
doc.build(s)
print("built")
