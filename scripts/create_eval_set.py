"""Create 60 deterministic labeled questions; first 30 dev, last 30 held-out test."""
import csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
questions=[]
for i in range(1,25):
    sid=f"SVC-{i:03d}"
    questions.append((f"single_{i:02d}",f"Who owns service {sid}?",f"service_{sid.lower().replace('-','_')}_catalog","single_hop","engineer"))
for i,(a,b) in enumerate([("SVC-002","SVC-001"),("SVC-003","SVC-006"),("SVC-013","SVC-023"),("SVC-007","SVC-008"),("SVC-009","SVC-024"),("SVC-010","SVC-005"),("SVC-017","SVC-001"),("SVC-021","SVC-002")],1):
    questions.append((f"multi_{i:02d}",f"If {a} is affected, which dependency owner should be coordinated with?",f"service_{a.lower().replace('-','_')}_catalog","multi_hop","engineer"))
for i in range(1,13):
    questions.append((f"incident_{i:02d}",f"What response is required for incident INC-{1000+i}?",f"incident_{i:03d}","incident","engineer"))
for i in range(1,9):
    questions.append((f"restricted_{i:02d}",f"What does leadership policy note {i:02d} require for release exceptions?",f"leadership_{i:03d}","permission_restricted","manager"))
for i in range(1,9):
    questions.append((f"unknown_{i:02d}",f"What is the office cafeteria menu for building {i}?", "", "unanswerable","engineer"))
assert len(questions)==60
with (ROOT/"eval"/"questions.csv").open("w",newline="",encoding="utf-8") as f:
    w=csv.writer(f);w.writerow(["question_id","question","expected_document_id","category","role"]);w.writerows(questions)
print("Wrote 60 questions: first 30 development, last 30 held-out test")
